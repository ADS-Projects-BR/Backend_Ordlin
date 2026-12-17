import uuid
from enum import Enum

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy import Enum as EnumSQL
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# ==========================================
# ENUMS
# ==========================================


class StatusBiblioteca(str, Enum):
    lendo = 'lendo'
    quero_ler = 'quero_ler'
    lido = 'lido'
    abandonado = 'abandonado'


# ==========================================
# USUARIOS
# ==========================================


class Usuario(Base):
    __tablename__ = 'usuarios'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome_usuario = Column(String(40), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    bio = Column(Text, nullable=True)
    nome_exibicao = Column(String(80), nullable=True)
    foto_perfil = Column(String(255), nullable=True)

    criado_em = Column(DateTime(timezone=True), server_default=func.now())
    atualizado_em = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    redefinicoes_senha = relationship(
        'RedefinicaoSenha', back_populates='usuario'
    )
    biblioteca = relationship('BibliotecaUsuario', back_populates='usuario')
    favoritos = relationship('ObraFavorita', back_populates='usuario')
    destaques = relationship('ObraDestaque', back_populates='usuario')
    avaliacoes = relationship('Avaliacoes', back_populates='usuario')
    listas = relationship('Listas', back_populates='usuario')


class RedefinicaoSenha(Base):
    __tablename__ = 'redefinicoes_senha'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id = Column(
        UUID(as_uuid=True),
        ForeignKey('usuarios.id', ondelete='CASCADE'),
        nullable=False,
    )
    token_hash = Column(String(255), nullable=False, unique=True)
    expira_em = Column(DateTime(timezone=True), nullable=False)
    criado_em = Column(DateTime(timezone=True), server_default=func.now())

    usuario = relationship('Usuario', back_populates='redefinicoes_senha')


# ==========================================
# BIBLIOTECA DO USUARIO
# ==========================================


class BibliotecaUsuario(Base):
    __tablename__ = 'bibliotecas_usuarios'

    __table_args__ = (
        UniqueConstraint(
            'usuario_id', 'obra_id', name='uq_usuario_obra_biblioteca'
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id = Column(
        UUID(as_uuid=True),
        ForeignKey('usuarios.id', ondelete='CASCADE'),
        nullable=False,
    )
    obra_id = Column(
        UUID(as_uuid=True),
        ForeignKey('obra.id', ondelete='CASCADE'),
        nullable=False,
    )
    status = Column(
        EnumSQL(StatusBiblioteca, name='status_biblioteca'),
        nullable=False,
    )
    adicionado_em = Column(DateTime(timezone=True), server_default=func.now())
    atualizado_em = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    usuario = relationship('Usuario', back_populates='biblioteca')
    obra = relationship('Obra', back_populates='usuarios_biblioteca')


# ==========================================
# FAVORITOS
# ==========================================


class ObraFavorita(Base):
    __tablename__ = 'obras_favoritas'

    __table_args__ = (
        UniqueConstraint(
            'usuario_id', 'obra_id', name='uq_usuario_obra_favorita'
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id = Column(
        UUID(as_uuid=True),
        ForeignKey('usuarios.id', ondelete='CASCADE'),
        nullable=False,
    )
    obra_id = Column(
        UUID(as_uuid=True),
        ForeignKey('obra.id', ondelete='CASCADE'),
        nullable=False,
    )
    criado_em = Column(DateTime(timezone=True), server_default=func.now())

    usuario = relationship('Usuario', back_populates='favoritos')
    obra = relationship('Obra', back_populates='favoritada_por')


# ==========================================
# OBRAS EM DESTAQUE
# ==========================================


class ObraDestaque(Base):
    __tablename__ = 'obras_destaque'

    __table_args__ = (
        UniqueConstraint(
            'usuario_id', 'posicao', name='uq_usuario_posicao_destaque'
        ),
        UniqueConstraint(
            'usuario_id', 'obra_id', name='uq_usuario_obra_destaque'
        ),
        CheckConstraint('posicao >= 1', name='ck_destaque_posicao'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    usuario_id = Column(
        UUID(as_uuid=True),
        ForeignKey('usuarios.id', ondelete='CASCADE'),
        nullable=False,
    )
    obra_id = Column(
        UUID(as_uuid=True),
        ForeignKey('obra.id', ondelete='CASCADE'),
        nullable=False,
    )
    posicao = Column(Integer, nullable=False)
    criado_em = Column(DateTime(timezone=True), server_default=func.now())

    usuario = relationship('Usuario', back_populates='destaques')
    obra = relationship('Obra', back_populates='destacada_por')


# ==========================================
# GENEROS DAS OBRAS
# ==========================================


class GeneroObra(str, Enum):
    romance = 'Romance'
    acao = 'Ação'
    fantasia = 'Fantasia'
    drama = 'Drama'
    misterio = 'Mistério'
    aventura = 'Aventura'
    terror = 'Terror'
    ficcao_cientifica = 'Ficção científica'


# ==========================================
# OBRAS
# ==========================================


class Obra(Base):
    __tablename__ = 'obra'

    __table_args__ = (
        CheckConstraint(
            "tipo IN ('manga', 'manhwa', 'manhua', 'livro')",
            name='ck_obra_tipo',
        ),
        CheckConstraint(
            "status_publicacao IN ('Em andamento', 'Completo', 'Em hiato')",
            name='ck_obra_status_publicacao',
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
    total_avaliacoes = Column(Integer, nullable=False, server_default='0')
    media_avaliacoes = Column(Float, nullable=True)
    generos = Column(EnumSQL(GeneroObra, name='genero_obra'), nullable=False)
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

    usuarios_biblioteca = relationship(
        'BibliotecaUsuario', back_populates='obra'
    )
    favoritada_por = relationship('ObraFavorita', back_populates='obra')
    destacada_por = relationship('ObraDestaque', back_populates='obra')
    avaliacoes = relationship('Avaliacoes', back_populates='obra')
    itens_listas = relationship('ItensLista', back_populates='obra')


# ==========================================
# GENEROS
# ==========================================


class Genero(Base):
    __tablename__ = 'genero'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome = Column(String(60), nullable=False, unique=True)
    slug = Column(String(70), nullable=False, unique=True)


class ObrasGenero(Base):
    __tablename__ = 'obras_genero'

    obra_id = Column(
        UUID(as_uuid=True),
        ForeignKey('obra.id', ondelete='CASCADE'),
        primary_key=True,
    )
    genero_id = Column(
        UUID(as_uuid=True),
        ForeignKey('genero.id', ondelete='CASCADE'),
        primary_key=True,
    )


# ==========================================
# AVALIACOES
# ==========================================


class Avaliacoes(Base):
    __tablename__ = 'avaliacoes'

    __table_args__ = (
        CheckConstraint(
            'nota BETWEEN 1 AND 5',
            name='ck_avaliacoes_nota',
        ),
        UniqueConstraint(
            'usuario_id',
            'obra_id',
            name='uq_usuario_obra_avaliacao',
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    usuario_id = Column(
        UUID(as_uuid=True),
        ForeignKey('usuarios.id', ondelete='CASCADE'),
        nullable=False,
    )
    obra_id = Column(
        UUID(as_uuid=True),
        ForeignKey('obra.id', ondelete='CASCADE'),
        nullable=False,
    )

    nome_usuario = Column(String(40), nullable=False)
    nota = Column(SmallInteger, nullable=False)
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

    usuario = relationship('Usuario', back_populates='avaliacoes')
    obra = relationship('Obra', back_populates='avaliacoes')


# ==========================================
# LISTAS PERSONALIZADAS
# ==========================================


class Listas(Base):
    __tablename__ = 'listas'

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    usuario_id = Column(
        UUID(as_uuid=True),
        ForeignKey('usuarios.id', ondelete='CASCADE'),
        nullable=False,
    )

    nome = Column(String(60), nullable=False)
    descricao = Column(String(300), nullable=True)
    url_capa = Column(Text, nullable=True)

    visibilidade = Column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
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

    usuario = relationship('Usuario', back_populates='listas')
    itens = relationship(
        'ItensLista',
        back_populates='lista',
        cascade='all, delete-orphan',
        passive_deletes=True,
    )


# ==========================================
# ITENS DAS LISTAS
# ==========================================


class ItensLista(Base):
    __tablename__ = 'itens_lista'

    __table_args__ = (
        UniqueConstraint('lista_id', 'obra_id', name='uq_itens_lista_obra'),
        CheckConstraint('posicao >= 1', name='ck_itens_lista_posicao'),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    lista_id = Column(
        UUID(as_uuid=True),
        ForeignKey('listas.id', ondelete='CASCADE'),
        nullable=False,
    )
    obra_id = Column(
        UUID(as_uuid=True),
        ForeignKey('obra.id', ondelete='CASCADE'),
        nullable=False,
    )

    posicao = Column(Integer, nullable=False)

    adicionado_em = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    lista = relationship('Listas', back_populates='itens')
    obra = relationship('Obra', back_populates='itens_listas')
