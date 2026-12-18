import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend_ordlin.core.models import GeneroObra


class WorkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    titulo: str = Field(max_length=200)
    titulo_alternativo: str | None = Field(default=None, max_length=200)
    tipo: Literal[
        'manga', 'manhwa', 'manhua', 'livro'
    ]  # Literal restringe o campo aos valores exatos do CheckConstraint.
    sinopse: str | None = None
    autor: str = Field(max_length=150)
    artista: str | None = Field(default=None, max_length=150)
    status_publicacao: Literal['Em andamento', 'Completo', 'Em hiato']
    total_unidades: int | None = Field(default=None, ge=0)
    tipo_unidade: str | None = Field(default=None, max_length=20)
    url_capa: str | None = None
    criado_em: datetime
    atualizado_em: datetime


class WorkDetailResponse(WorkResponse):
    generos: GeneroObra
    total_avaliacoes: int
    media_avaliacoes: float | None = None


class WorkListResponse(BaseModel):
    obras: list[WorkResponse]


class WorkLimit(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=12, ge=1, le=50)


class GenreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nome: str = Field(max_length=60)
    slug: str = Field(max_length=70)


class ReviewCreate(BaseModel):
    nota: int = Field(ge=1, le=5)
    comentario: str | None = Field(default=None, max_length=500)


class ReviewUpdate(BaseModel):
    nota: int | None = Field(default=None, ge=1, le=5)
    comentario: str | None = Field(default=None, max_length=500)


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    obra_id: uuid.UUID
    nome_usuario: str
    nota: int = Field(ge=1, le=5)
    comentario: str | None = Field(default=None, max_length=500)
    criado_em: datetime
    atualizado_em: datetime


class ListReviewResponse(BaseModel):
    avaliacoes: list[ReviewResponse]


class ReadingListCreate(BaseModel):
    nome: str = Field(max_length=60)
    descricao: str | None = Field(default=None, max_length=300)
    visibilidade: bool = Field(default=False)
    url_capa: str | None = None


class ReadingListUpdate(BaseModel):
    nome: str | None = Field(default=None, max_length=60)
    descricao: str | None = Field(default=None, max_length=300)
    visibilidade: bool | None = None
    url_capa: str | None = None


class ReadingListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    usuario_id: uuid.UUID
    nome: str
    descricao: str | None = Field(default=None, max_length=300)
    visibilidade: bool
    url_capa: str | None = None
    criado_em: datetime
    atualizado_em: datetime


class ReadingListDetailResponse(BaseModel):
    lists: list[ReadingListResponse]


class ReadingListItemCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    obra_id: uuid.UUID
    lista_id: uuid.UUID
    posicao: int | None = Field(default=None, ge=1)


class ReadingListItemUpdate(BaseModel):
    posicao: int | None = Field(default=None, ge=1)


class ReadingListItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    posicao: int
    adicionado_em: datetime
    obra: WorkResponse


class ReadingListItemDetailResponse(ReadingListResponse):
    # Coloca os itens da lista de forma aninhada.
    itens: list[ReadingListItemResponse] = []
