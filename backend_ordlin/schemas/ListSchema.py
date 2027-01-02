import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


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
    work_id: uuid.UUID


class ReadingListItemDetailResponse(BaseModel):
    # Coloca os itens da lista de forma aninhada.
    items: list[ReadingListItemResponse] = []
