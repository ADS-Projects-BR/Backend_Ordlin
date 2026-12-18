import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Avaliacoes, ItensLista, Listas, Usuario
from backend_ordlin.core.security import (
    get_current_user,
    get_password_hash,
)
from backend_ordlin.schemas.userSchema import (
    FilterPage,
    UserCadastro,
    UserList,
    UserPublic,
    UserUpdate,
)
from backend_ordlin.schemas.WorkSchemas import (
    ListReviewResponse,
    ReadingListDetailResponse,
    ReadingListItemDetailResponse,
)

app = APIRouter(prefix='/api/v1/users', tags=['users'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[Usuario, Depends(get_current_user)]


@app.post('/create_user/', status_code=201, response_model=UserPublic)
async def create_user(user: UserCadastro, session: Session):

    db_user = await session.scalar(
        select(Usuario).where(
            or_(
                Usuario.nome_usuario == user.nome_usuario,
                Usuario.email == user.email,
            )
        )
    )

    if db_user:
        if db_user.nome_usuario == user.nome_usuario:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail='O nome de Usuário já existe.',
            )
        if db_user.email == user.email:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail='Esse Email já existe.',
            )

    db_user = Usuario(
        nome_usuario=user.nome_usuario,
        email=user.email,
        senha_hash=get_password_hash(user.senha),
    )
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user


@app.get('/users/', response_model=UserList)
async def list_users(
    session: Session,
    current_user: CurrentUser,
    filter_users: Annotated[FilterPage, Query()],
):
    user = await session.scalars(
        select(Usuario).limit(filter_users.limit).offset(filter_users.offset)
    )
    return {'usuarios': user.all()}


@app.put('/update/{user_id}', response_model=UserPublic)
async def update_user(
    user_id: uuid.UUID,
    user: UserUpdate,
    session: Session,
    current_user: CurrentUser,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    update_data = user.model_dump(exclude_unset=True)
    for field_name in ('email', 'nome_usuario', 'nome_exibicao', 'bio'):
        if field_name in update_data:
            setattr(current_user, field_name, update_data[field_name])
    if 'senha' in update_data:
        current_user.senha_hash = get_password_hash(update_data['senha'])

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=HTTPStatus.CONFLICT,
            detail='Usuário ou Email já existe',
        )

    await session.refresh(current_user)
    return current_user


@app.delete('/delete/{user_id}')
async def delete_user(
    user_id: uuid.UUID, current_user: CurrentUser, session: Session
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    await session.delete(current_user)
    await session.commit()

    return {'Mensagem': 'Usuário deletado'}


@app.get(
    '/{nome_usuario}/reviews',
    status_code=HTTPStatus.OK,
    response_model=ListReviewResponse
)
async def list_user_reviews(session: Session, nome_usuario: str):
    user = await session.scalar(
        select(Usuario).where(Usuario.nome_usuario == nome_usuario)
    )
    if not user:
        raise HTTPException(
            detail='Usuário não encontrado',
            status_code=HTTPStatus.NOT_FOUND,
        )

    user_reviews = await session.scalars(
        select(Avaliacoes).where(Avaliacoes.usuario_id == user.id)
    )
    all_user_reviews = user_reviews.all()

    return ListReviewResponse(avaliacoes=all_user_reviews)


@app.get(
    '/{nome_usuario}/list',
    status_code=HTTPStatus.OK,
    response_model=ReadingListDetailResponse,
)
async def user_lists(session: Session, nome_usuario: str):
    user = await session.scalar(
        select(Usuario).where(Usuario.nome_usuario == nome_usuario)
    )
    if not user:
        raise HTTPException(
            detail='Usuário não encontrado',
            status_code=HTTPStatus.NOT_FOUND,
        )
    lists_user = await session.scalars(
        select(Listas).where(Listas.usuario_id == user.id,
        Listas.publico.is_(True))
    )
    all_lists_user = lists_user.all()

    return ReadingListDetailResponse(lists=all_lists_user)


@app.get('/{nome_usuario}/list/{list_id}',
    status_code=HTTPStatus.OK,
    response_model=ReadingListItemDetailResponse
)
async def user_list_itens(
    session: Session,
    nome_usuario: str,
    list_id: uuid.UUID,
):
    user = await session.scalar(
        select(Usuario).where(Usuario.nome_usuario == nome_usuario)
    )

    if not user:
        raise HTTPException(
            detail='Usuário não encontrado',
            status_code=HTTPStatus.NOT_FOUND,
        )

    reading_list = await session.scalar(
        select(Listas).where(Listas.id == list_id,
        Listas.usuario_id == user.id,
        Listas.publico.is_(True)
        )
    )

    if not reading_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND
        )

    list_items = await session.scalars(
        select(ItensLista).where(ItensLista.lista_id == reading_list.id,)
    )

    all_list_items = list_items.all()
    return ReadingListItemDetailResponse(itens=all_list_items)
