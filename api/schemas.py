from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
from uuid import UUID

# --- SCHEMAS DE USUÁRIO ---

# O que o usuário precisa enviar para se cadastrar
class UsuarioCadastro(BaseModel):
    email: EmailStr
    senha: str = Field(..., min_length=6, description="A senha deve ter no mínimo 6 caracteres")

# O que o usuário envia para fazer Login
class UsuarioLogin(BaseModel):
    email: EmailStr
    senha: str

# O que o site responde de volta após o login (Token de Sessão Seguro)
class Token(BaseModel):
    access_token: str
    token_type: str

# Dados do perfil do usuário que o site pode exibir
class UsuarioPerfil(BaseModel):
    id: UUID
    email: EmailStr
    nvidia_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    data_criacao: datetime

    class Config:
        from_attributes = True


# --- SCHEMAS DE LICENÇA (GGMAX) ---

# Esquema para o usuário enviar a chave que comprou na GGMAX para ativar
class AtivarLicenca(BaseModel):
    chave_ggmax: str

# Resposta do sistema confirmando os detalhes da ativação
class LicencaInfo(BaseModel):
    chave_ggmax: str
    dias_duracao: int
    data_ativacao: Optional[datetime]
    data_expiracao: Optional[datetime]
    status: str

    class Config:
        from_attributes = True


# --- SCHEMAS DO CHAT (IA) ---

# O que o chat do site envia para a nossa API (a pergunta do usuário)
class MensagemEnviar(BaseModel):
    mensagem: str

# O formato que o histórico de conversas usa
class MensagemHistorico(BaseModel):
    funcao: str  # 'user' ou 'assistant'
    conteudo: str
    data_envio: datetime

    class Config:
        from_attributes = True

        # Esquema para receber as chaves de API que o usuário deseja salvar
class SalvarApiKey(BaseModel):
    nvidia_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None


    # Esquema para o administrador criar novas chaves
class GerarLicenca(BaseModel):
    dias_duracao: int = Field(..., description="Quantidade de dias da licença (ex: 7 ou 30)")