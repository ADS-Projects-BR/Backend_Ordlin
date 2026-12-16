import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserPublic(BaseModel):
    id: uuid.UUID
    nome_usuario: str
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)


class UserCadastro(BaseModel):
    nome_usuario: str
    email: EmailStr
    senha: str


class UserLogin(BaseModel):
    email: EmailStr
    senha: str


class UserList(BaseModel):
    usuarios = list[UserPublic]


class UserUpdate(UserCadastro):
    """
    Uma classe responsavel por criar objetos e atualizar seus valores.
    O campo pode receber um valor str ou ser opcional
    """

    nome_usuario: str | None = None
    nome_exibicao: str | None = None
    bio: str | None = None


class FilterPage(BaseModel):
    limit: int = Field(ge=1, default=10)
    offset: int = Field(ge=0, default=10)
