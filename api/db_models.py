import uuid
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from .database import Base

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    nvidia_api_key = Column(Text, nullable=True)
    openrouter_api_key = Column(Text, nullable=True)
    data_criacao = Column(DateTime(timezone=True), server_default=func.now())

class Licenca(Base):
    __tablename__ = "licencas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    chave_ggmax = Column(String(100), unique=True, nullable=False)
    usuario_id = Column(UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True)
    dias_duracao = Column(Integer, nullable=False)
    data_ativacao = Column(DateTime(timezone=True), nullable=True)
    data_expiracao = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(20), default="disponivel")

class HistoricoConversa(Base):
    __tablename__ = "historico_conversas"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id = Column(UUID(as_uuid=True), ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False)
    funcao = Column(String(20), nullable=False)  # 'user' ou 'assistant'
    conteudo = Column(Text, nullable=False)
    data_envio = Column(DateTime(timezone=True), server_default=func.now())