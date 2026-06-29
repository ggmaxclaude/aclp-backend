import secrets
import os
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from .database import get_db
from . import db_models as models
from . import schemas

router = APIRouter(prefix="/admin-licencas", tags=["Painel de Licenças GGMAX"])

ADMIN_SECRET_KEY = os.getenv("ADMIN_SECRET_KEY")
if not ADMIN_SECRET_KEY:
    raise RuntimeError("ADMIN_SECRET_KEY não configurada no .env")

def verificar_admin_key(x_admin_key: str = Header(..., description="Chave secreta do Administrador")):
    if x_admin_key != ADMIN_SECRET_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Acesso negado. Chave de administrador inválida."
        )
    return x_admin_key

@router.post("/gerar", response_model=schemas.LicencaInfo)
def gerar_nova_licenca(
    dados: schemas.GerarLicenca,
    db: Session = Depends(get_db),
    _ = Depends(verificar_admin_key)
):
    parte1 = secrets.token_hex(4).upper()
    parte2 = secrets.token_hex(4).upper()
    chave_gerada = f"BIG-{parte1}-{parte2}"

    nova_licenca = models.Licenca(
        chave_ggmax=chave_gerada,
        dias_duracao=dados.dias_duracao,
        status="disponivel"
    )
    db.add(nova_licenca)
    db.commit()
    db.refresh(nova_licenca)
    return nova_licenca

@router.get("/listar")
def listar_todas_as_licencas(
    db: Session = Depends(get_db),
    _ = Depends(verificar_admin_key)
):
    return db.query(models.Licenca).all()