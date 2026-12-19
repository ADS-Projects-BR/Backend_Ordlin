import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserPublic(BaseModel):
    id: uuid.UUID
    username: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserListResponse(BaseModel):
    users: list[UserPublic]


class UserUpdate(BaseModel):
    """Campos aceitos ao atualizar um usuario existente."""

    email: EmailStr | None = None
    password: str | None = None
    username: str | None = None
    display_name: str | None = None
    bio: str | None = None


class PageFilter(BaseModel):
    limit: int = Field(ge=1, default=10)
    offset: int = Field(ge=0, default=0)
