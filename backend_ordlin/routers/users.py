from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Usuario
from backend_ordlin.schemas.userSchema import (
   FilterPage,
   UserCadastro,
   UserList,
   UserPublic,
   UserUpdate,
)

app = APIRouter(prefix='api/v1/users', tags=['Users'])
Session = Annotated[AsyncSession, Depends(get_session)]


@app.post('/create_user/', status_code=201, response_model=UserPublic)
async def create_user(user: UserCadastro, session: Session):

   try:

        db_user = await session.scalar(
            Select(Usuario).where(
                Usuario.nome_usuario == user.nome_usuario | (Usuario.emaill == user.email)
            )

        )

        if db_user:
            if db_user.nome_usuario == user.nome_usuario:
                raise HTTPException(
                    status_code=HTTPStatus.BAD_REQUEST,
                    detail='O nome de Usuário já existe.'
                )
        elif db_user.email == user.email:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail='O nome de Usuário já existe.',
            )
        elif db_user.email == user.email:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST, detail='Email já existe'
            )

        db_user = Usuario(
            nome_usuario=user.nome_usuario,
            email=user.email,
            senha=user.senha
        )
        session.add(db_user)
        await session.commit()
        await session.refresh(db_user)
        return db_user


   except Exception as erro:
      return f'Ocorreu um erro {erro}'



@app.get('/users/', response_model=UserList)
async def list_users(
    session: Session,
    filter_users: Annotated[FilterPage, Query()]

    ):
    try:
        user = await session.scalars(select(Usuario).limit(filter_users.limit).offset(filter_users.offset))
        return {'Usuários': user}
    except Exception as erro:
        return f'Ocorreu um erro {erro}'


@app.put('/update/{user_id}', response_model=UserPublic)
async def update_user(user_id: int, user: UserUpdate, session: Session):
    db_user = await session.scalar(select(Usuario).where(Usuario.id == user_id)
    )

    if not db_user:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail=' Usuário não encontrado'
        )
    db_user.email = user.email
    db_user.nome_usuario = user.nome_usuario
    db_user.senha = user.senha
    db_user.bio = user.bio

    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user


@app.delete('/delete/{user_id}', response_model=UserPublic)
async def delete_user(user_id: int, user: UserPublic, session: Session):
    db_user = await session.scalar(
        Select(Usuario).where(Usuario.id == user.id)
    )
    if not db_user:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND, detail=' Usuário não encontrado'
        )
    session.delete(db_user)
    await session.commit()
    await session.refresh(db_user)
    return {'Mensagem': 'Usuário deletado'}
