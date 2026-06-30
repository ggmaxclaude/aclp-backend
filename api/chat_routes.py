import os
import httpx
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

from sqlalchemy.orm import Session

from .database import get_db
from . import db_models as models, schemas, auth_utils

router = APIRouter(prefix="/chat", tags=["Chat com IA"])

NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")


@router.post("/enviar", response_model=schemas.MensagemHistorico)
@limiter.limit("10/minute")
async def enviar_mensagem_chat(
    request: Request,
    dados: schemas.MensagemEnviar,
    email_usuario: str = Depends(auth_utils.get_usuario_atual),
    db: Session = Depends(get_db)
):
    db_usuario = db.query(models.Usuario).filter(models.Usuario.email == email_usuario).first()
    if not db_usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    # Verifica licença ativa
    agora = datetime.now(timezone.utc)
    licenca_valida = db.query(models.Licenca).filter(
        models.Licenca.usuario_id == db_usuario.id,
        models.Licenca.status == "ativa",
        models.Licenca.data_expiracao > agora
    ).first()

    if not licenca_valida:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso expirado ou sem licença ativa.")

    # Pega e descriptografa a API key do usuário
    chave_cifrada = db_usuario.nvidia_api_key or db_usuario.openrouter_api_key
    if not chave_cifrada:
        raise HTTPException(status_code=400, detail="Configure sua própria API Key no perfil.")

    try:
        api_key_cliente = auth_utils.descriptografar_api_key(chave_cifrada)
    except Exception:
        raise HTTPException(status_code=500, detail="Erro ao processar sua API Key.")

    # Busca histórico das últimas 10 mensagens para contexto
    historico = db.query(models.HistoricoConversa)\
        .filter(models.HistoricoConversa.usuario_id == db_usuario.id)\
        .order_by(models.HistoricoConversa.data_envio.desc())\
        .limit(10).all()

    mensagens = [{"role": m.funcao, "content": m.conteudo} for m in reversed(historico)]
    mensagens.append({"role": "user", "content": dados.mensagem})

    # Salva mensagem do usuário
    nova_mensagem_usuario = models.HistoricoConversa(
        usuario_id=db_usuario.id,
        funcao="user",
        conteudo=dados.mensagem
    )
    db.add(nova_mensagem_usuario)
    db.commit()

    # Chama a IA
    headers = {"Authorization": f"Bearer {api_key_cliente}", "Content-Type": "application/json"}
    payload = {
        "model": "meta/llama-3.1-70b-instruct",
        "messages": mensagens,
        "temperature": 0.2,
        "max_tokens": 1024
    }

    try:
        async with httpx.AsyncClient(timeout=90.0) as client:
            resposta_ia = await client.post(f"{NVIDIA_BASE_URL}/chat/completions", json=payload, headers=headers)
        if resposta_ia.status_code != 200:
            raise HTTPException(status_code=502, detail="Erro na API parceira de IA.")
        texto_resposta_ia = resposta_ia.json()["choices"][0]["message"]["content"]
    except httpx.RequestError as e:
        raise HTTPException(status_code=500, detail=f"Erro interno de comunicação: {type(e).__name__}: {str(e)}")

    # Salva resposta da IA
    nova_mensagem_ia = models.HistoricoConversa(
        usuario_id=db_usuario.id,
        funcao="assistant",
        conteudo=texto_resposta_ia
    )
    db.add(nova_mensagem_ia)
    db.commit()
    db.refresh(nova_mensagem_ia)

    return nova_mensagem_ia