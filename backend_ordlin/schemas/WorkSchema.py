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
