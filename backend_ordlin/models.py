import uuid

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from backend_ordlin.database import Base


class Obras(Base):
    __tablename__ = 'obras'
    __table_args__ = (
        CheckConstraint(
            "tipo IN ('manga', 'manhwa', 'manhua', 'livro')",
            name='ck_obras_tipo',
        ),
        CheckConstraint(
            "status_publicacao IN ('Em andamento', 'Completo', 'Em hiato')",
            name='ck_obras_status_publicacao',
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    titulo = Column(String(200), nullable=False)
    titulo_alternativo = Column(String(200), nullable=True)
    tipo = Column(String(20), nullable=False)
    sinopse = Column(Text, nullable=True)
    autor = Column(String(150), nullable=False)
    artista = Column(String(150), nullable=True)
    status_publicacao = Column(String(20), nullable=False)
    total_unidades = Column(Integer, nullable=True)
    tipo_unidade = Column(String(20), nullable=True)
    url_capa = Column(Text, nullable=True)
    criado_em = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    atualizado_em = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
