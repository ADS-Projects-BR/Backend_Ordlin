import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from backend_ordlin.core.models import WorkGenre


class WorkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str = Field(max_length=200)
    alternate_title: str | None = Field(default=None, max_length=200)
    work_type: Literal[
        'manga', 'manhwa', 'manhua', 'book'
    ]  # Literal restringe o campo aos valores exatos do CheckConstraint.
    synopsis: str | None = None
    author: str = Field(max_length=150)
    artist: str | None = Field(default=None, max_length=150)
    publication_status: Literal['In progress', 'Completed', 'On hiatus']
    total_units: int | None = Field(default=None, ge=0)
    unit_type: str | None = Field(default=None, max_length=20)
    cover_url: str | None = None
    created_at: datetime
    updated_at: datetime


class WorkDetailResponse(WorkResponse):
    genres: WorkGenre
    total_reviews: int
    average_rating: float | None = None


class WorkListResponse(BaseModel):
    works: list[WorkResponse]


class WorkLimit(BaseModel):
    page: int = Field(default=1, ge=1)
    limit: int = Field(default=12, ge=1, le=50)


class GenreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str = Field(max_length=60)
    slug: str = Field(max_length=70)


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=500)


class ReviewUpdate(BaseModel):
    rating: int | None = Field(default=None, ge=1, le=5)
    comment: str | None = Field(default=None, max_length=500)


class ReviewResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    work_id: uuid.UUID
    username: str
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=500)
    created_at: datetime
    updated_at: datetime


class ListReviewResponse(BaseModel):
    reviews: list[ReviewResponse]


class ReadingListCreate(BaseModel):
    name: str = Field(max_length=60)
    description: str | None = Field(default=None, max_length=300)
    is_public: bool = Field(default=False)
    cover_url: str | None = None


class ReadingListUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=60)
    description: str | None = Field(default=None, max_length=300)
    is_public: bool | None = None
    cover_url: str | None = None


class ReadingListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    description: str | None = Field(default=None, max_length=300)
    is_public: bool
    cover_url: str | None = None
    created_at: datetime
    updated_at: datetime


class ReadingListDetailResponse(BaseModel):
    lists: list[ReadingListResponse]


class ReadingListItemCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    work_id: uuid.UUID
    reading_list_id: uuid.UUID
    position: int | None = Field(default=None, ge=1)


class ReadingListItemUpdate(BaseModel):
    position: int | None = Field(default=None, ge=1)


class ReadingListItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    position: int
    added_at: datetime
    work: uuid.UUID


class ReadingListItemDetailResponse(BaseModel):
    # Coloca os itens da lista de forma aninhada.
    items: list[ReadingListItemResponse] = []
