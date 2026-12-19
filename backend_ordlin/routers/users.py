import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Review, ReadingListItem, ReadingList, User
from backend_ordlin.core.security import (
    get_current_user,
    get_password_hash,
)
from backend_ordlin.schemas.userSchema import (
    PageFilter,
    UserCreate,
    UserListResponse,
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
CurrentUser = Annotated[User, Depends(get_current_user)]


@app.post('/create_user/', status_code=201, response_model=UserPublic)
async def create_user(user: UserCreate, session: Session):

    db_user = await session.scalar(
        select(User).where(
            or_(
                User.username == user.username,
                User.email == user.email,
            )
        )
    )

    if db_user:
        if db_user.username == user.username:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail='O nome de Usuário já existe.',
            )
        if db_user.email == user.email:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail='Esse Email já existe.',
            )

    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=get_password_hash(user.password),
    )
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    return db_user


@app.get('/users/', response_model=UserListResponse)
async def list_users(
    session: Session,
    current_user: CurrentUser,
    user_pagination: Annotated[PageFilter, Query()],
):
    user = await session.scalars(
        select(User).limit(user_pagination.limit).offset(user_pagination.offset)
    )
    return {'users': user.all()}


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
    for field_name in ('email', 'username', 'display_name', 'bio'):
        if field_name in update_data:
            setattr(current_user, field_name, update_data[field_name])
    if 'password' in update_data:
        current_user.hashed_password = get_password_hash(update_data['password'])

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

    return {'message': 'Usuário deletado'}


@app.get(
    '/{username}/reviews',
    status_code=HTTPStatus.OK,
    response_model=ListReviewResponse
)
async def list_user_reviews(session: Session, username: str):
    user = await session.scalar(
        select(User).where(User.username == username)
    )
    if not user:
        raise HTTPException(
            detail='Usuário não encontrado',
            status_code=HTTPStatus.NOT_FOUND,
        )

    user_reviews = await session.scalars(
        select(Review).where(Review.user_id == user.id)
    )
    user_reviews = user_reviews.all()

    return ListReviewResponse(reviews=user_reviews)


@app.get(
    '/{username}/list',
    status_code=HTTPStatus.OK,
    response_model=ReadingListDetailResponse,
)
async def user_lists(session: Session, username: str):
    user = await session.scalar(
        select(User).where(User.username == username)
    )
    if not user:
        raise HTTPException(
            detail='Usuário não encontrado',
            status_code=HTTPStatus.NOT_FOUND,
        )
    user_lists = await session.scalars(
        select(ReadingList).where(ReadingList.user_id == user.id,
        ReadingList.is_public.is_(True))
    )
    public_lists = user_lists.all()

    return ReadingListDetailResponse(lists=public_lists)


@app.get('/{username}/list/{list_id}',
    status_code=HTTPStatus.OK,
    response_model=ReadingListItemDetailResponse
)
async def get_user_list_items(
    session: Session,
    username: str,
    list_id: uuid.UUID,
):
    user = await session.scalar(
        select(User).where(User.username == username)
    )

    if not user:
        raise HTTPException(
            detail='Usuário não encontrado',
            status_code=HTTPStatus.NOT_FOUND,
        )

    reading_list = await session.scalar(
        select(ReadingList).where(ReadingList.id == list_id,
        ReadingList.user_id == user.id,
        ReadingList.is_public.is_(True)
        )
    )

    if not reading_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND
        )

    reading_list_items = await session.scalars(
        select(ReadingListItem).where(ReadingListItem.reading_list_id == reading_list.id,)
    )

    all_list_items = reading_list_items.all()
    return ReadingListItemDetailResponse(items=all_list_items)
