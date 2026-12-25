from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class FavoriteWorkCreate(BaseModel):
    work_id: UUID


class FavoriteWorkPublic(BaseModel):
    id: UUID
    user_id: UUID
    work_id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class FavoriteList(BaseModel):
    favorites: list[FavoriteWorkPublic]


class TopWorkCreate(BaseModel):
    work_id: UUID
    position: int = Field(ge=1, le=5)


class TopWorkPublic(BaseModel):
    id: UUID
    user_id: UUID
    work_id: UUID
    position: int
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TopWorkList(BaseModel):
    top_work: list[TopWorkPublic]


class TopWorkUpdateList(BaseModel):
    top_work: list[TopWorkCreate] = Field(min_length=1, max_length=5)


class TopWorkUpdate(BaseModel):
    position: int = Field(ge=1, le=5)
