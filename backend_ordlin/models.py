import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    false,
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


class Generos(Base):
    __tablename__ = 'generos'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome = Column(String(60), nullable=False, unique=True)
    slug = Column(String(70), nullable=False, unique=True)


class ObrasGeneros(Base):
    __tablename__ = 'obras_generos'

    obras_id = Column(
        UUID(as_uuid=True),
        ForeignKey('obras.id', ondelete='CASCADE'),
        primary_key=True,
        )
    generos_id = Column(
        UUID(as_uuid=True),
        ForeignKey('generos.id', ondelete='CASCADE'),
        primary_key=True,
    )


class Avaliacoes(Base):
    __tablename__ = 'avaliacoes'
    __table_args__ = (
        CheckConstraint('nota BETWEEN 1 AND 5', name='ck_avaliacoes_nota')
    )

    id = Column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True
    )
    usuarios_id = Column(
        UUID(as_uuid=True),
        ForeignKey('', ondelete='CASCADE'),
        nullable=False,
        )
    obras_id = Column(
            UUID(as_uuid=True),
            ForeignKey('obras.id', ondelete='CASCADE'),
            primary_key=True,
            unique=True,
            )
    notas = Column(SmallInteger, nullable=False)
    comentario = Column(String(500), nullable=True)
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


class Listas(Base):
    __tablename__ = 'listas'

    id = Column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True
    )
    usuarios_id = Column(
        UUID(as_uuid=True),
        ForeignKey('', ondelete='CASCADE'),
        nullable=False,
    )
    nome = Column(String(60), nullable=False)
    descricao = Column(String(300), nullable=True)
    url_capa = Column(Text, nullable=True)
    publica = Column(
        Boolean, nullable=False, default=False, server_default=false()
    )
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


class ItensLista(Base):
    __tablename__ = 'itens_lista'
    __table_args__ = (
        UniqueConstraint('lista_id', 'obra_id', name='uq_itens_lista_obra'),
        CheckConstraint('posicao >= 1', name='ck_itens_lista_posicao'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    listas_id = Column(
        UUID(as_uuid=True),
        ForeignKey('listas.id', ondelete='CASCADE'),
        nullable=False
        )
    obras_id = Column(
         UUID(as_uuid=True),
        ForeignKey('obras.id', ondelete='CASCADE'),
        nullable=False
    )
    posicao = Column(Integer, nullable=False)
    adicionado_em = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )


