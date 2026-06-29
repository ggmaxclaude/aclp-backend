import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext
from cryptography.fernet import Fernet
from dotenv import load_dotenv
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

load_dotenv()

# --- SENHA ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# --- JWT ---
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "uma_chave_secreta_e_longa_para_seguranca_do_saas_123")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440

# --- CRIPTOGRAFIA DE API KEYS ---
FERNET_KEY = os.getenv("FERNET_KEY")
fernet = Fernet(FERNET_KEY) if FERNET_KEY else None

# --- OAUTH2 ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def gerar_senha_hash(senha: str) -> str:
    return pwd_context.hash(senha)


def verificar_senha(senha_limpa: str, senha_hash: str) -> bool:
    return pwd_context.verify(senha_limpa, senha_hash)


def criar_token_acesso(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def descodificar_token(token: str) -> Optional[str]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except JWTError:
        return None


def criptografar_api_key(chave: str) -> str:
    if not fernet:
        raise ValueError("FERNET_KEY não configurada no .env")
    return fernet.encrypt(chave.encode()).decode()


def descriptografar_api_key(chave_cifrada: str) -> str:
    if not fernet:
        raise ValueError("FERNET_KEY não configurada no .env")
    return fernet.decrypt(chave_cifrada.encode()).decode()


def get_usuario_atual(token: str = Depends(oauth2_scheme)):
    email = descodificar_token(token)
    if not email:
        raise HTTPException(status_code=401, detail="Token inválido ou expirado.")
    return email