from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from .database import get_db
from . import db_models as models, schemas, auth_utils

router = APIRouter(prefix="/auth", tags=["Autenticação"])

from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)


@router.post("/cadastro", response_model=schemas.UsuarioPerfil, status_code=status.HTTP_201_CREATED)
def cadastrar_usuario(usuario: schemas.UsuarioCadastro, db: Session = Depends(get_db)):
    usuario_existente = db.query(models.Usuario).filter(models.Usuario.email == usuario.email).first()
    if usuario_existente:
        raise HTTPException(status_code=400, detail="Este e-mail já está cadastrado no sistema.")

    novo_usuario = models.Usuario(
        email=usuario.email,
        senha_hash=auth_utils.gerar_senha_hash(usuario.senha)
    )
    db.add(novo_usuario)
    db.commit()
    db.refresh(novo_usuario)
    return novo_usuario


@router.post("/login", response_model=schemas.Token)
@limiter.limit("5/minute")
def login_usuario(request: Request, usuario: schemas.UsuarioLogin, db: Session = Depends(get_db)):
    db_usuario = db.query(models.Usuario).filter(models.Usuario.email == usuario.email).first()
    if not db_usuario or not auth_utils.verificar_senha(usuario.senha, db_usuario.senha_hash):
        raise HTTPException(status_code=400, detail="E-mail ou senha incorretos.")

    token_acesso = auth_utils.criar_token_acesso(data={"sub": db_usuario.email})
    return {"access_token": token_acesso, "token_type": "bearer"}


@router.post("/ativar-licenca", response_model=schemas.LicencaInfo)
def ativar_licenca(
    dados: schemas.AtivarLicenca,
    email_usuario: str = Depends(auth_utils.get_usuario_atual),
    db: Session = Depends(get_db)
):
    db_usuario = db.query(models.Usuario).filter(models.Usuario.email == email_usuario).first()
    if not db_usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    db_licenca = db.query(models.Licenca).filter(
        models.Licenca.chave_ggmax == dados.chave_ggmax
    ).first()

    if not db_licenca or db_licenca.status != "disponivel":
        raise HTTPException(status_code=400, detail="Licença inválida ou já utilizada.")

    agora = datetime.now(timezone.utc)
    db_licenca.usuario_id = db_usuario.id
    db_licenca.data_ativacao = agora
    db_licenca.data_expiracao = agora + timedelta(days=db_licenca.dias_duracao)
    db_licenca.status = "ativa"

    db.commit()
    db.refresh(db_licenca)
    return db_licenca

# Nova rota adicionada para a Etapa 5
@router.put("/salvar-api-key")
def salvar_api_key(
    dados: schemas.SalvarApiKey,
    email_usuario: str = Depends(auth_utils.get_usuario_atual),
    db: Session = Depends(get_db)
):
    # Busca o usuário logado no banco de dados
    db_usuario = db.query(models.Usuario).filter(models.Usuario.email == email_usuario).first()
    if not db_usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    # Valida se pelo menos uma chave foi enviada
    if not dados.nvidia_api_key and not dados.openrouter_api_key:
        raise HTTPException(status_code=400, detail="Informe pelo menos uma API Key para salvar.")

    # Se ele enviou a chave da NVIDIA, criptografa antes de salvar
    if dados.nvidia_api_key:
        db_usuario.nvidia_api_key = auth_utils.criptografar_api_key(dados.nvidia_api_key)
        
    # Se ele enviou a chave do OpenRouter, criptografa antes de salvar
    if dados.openrouter_api_key:
        db_usuario.openrouter_api_key = auth_utils.criptografar_api_key(dados.openrouter_api_key)

    db.commit()
    return {"detail": "API Key salva e criptografada com sucesso."}


@router.get("/perfil")
def perfil_usuario(
    email_usuario: str = Depends(auth_utils.get_usuario_atual),
    db: Session = Depends(get_db)
):
    db_usuario = db.query(models.Usuario).filter(models.Usuario.email == email_usuario).first()
    if not db_usuario:
        raise HTTPException(status_code=404, detail="Usuario nao encontrado.")

    licenca = db.query(models.Licenca).filter(
        models.Licenca.usuario_id == db_usuario.id,
        models.Licenca.status == "ativa"
    ).first()

    return {
        "email": db_usuario.email,
        "licenca_ativa": licenca is not None,
        "data_expiracao": licenca.data_expiracao if licenca else None,
        "dias_duracao": licenca.dias_duracao if licenca else None,
        "status": licenca.status if licenca else "sem licenca"
    }