import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import ReadingList, ReadingListItem, User
from backend_ordlin.core.security import get_current_user
from backend_ordlin.schemas.ListSchema import (
    ReadingListCreate,
    ReadingListDetailResponse,
    ReadingListItemCreate,
    ReadingListItemDetailResponse,
    ReadingListItemResponse,
    ReadingListItemUpdate,
    ReadingListResponse,
    ReadingListUpdate,
)

app = APIRouter(prefix='/api/v1/lists', tags=['lists'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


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
        select(ReadingListItem).where(
            ReadingListItem.reading_list_id == reading_list.id
        )
    )

    all_list_items = reading_list_items.all()
    return ReadingListItemDetailResponse(items=all_list_items)


@app.post(
    '/',
    status_code=HTTPStatus.CREATED,
    response_model=ReadingListResponse
)
async def create_list(
    session: Session,
    user_id: uuid.UUID,
    current_user: CurrentUser,
    reading_list_data: ReadingListCreate,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    reading_list = ReadingList(
        user_id=current_user.id,
        name=reading_list_data.name,
        description=reading_list_data.description,
        is_public=reading_list_data.is_public,
        cover_url=reading_list_data.cover_url,
    )

    session.add(reading_list)
    await session.commit()
    await session.refresh(reading_list)

    return reading_list


@app.patch(
    '/{list_id}',
    status_code=HTTPStatus.OK,
    response_model=ReadingListResponse
)
async def update_list(
    session: Session,
    user_id: uuid.UUID,
    list_id: uuid.UUID,
    current_user: CurrentUser,
    reading_list_data: ReadingListUpdate,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    db_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == current_user.id, ReadingList.id == list_id)
    )

    if not db_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    for k, v in reading_list_data.model_dump(exclude_unset=True).items():
        setattr(db_list, k, v)

    session.add(db_list)
    await session.commit()
    await session.refresh(db_list)

    return db_list


@app.delete(
    '/{list_id}',
    status_code=HTTPStatus.OK,
)
async def delete_list(
    session: Session,
    user_id: uuid.UUID,
    list_id: uuid.UUID,
    current_user: CurrentUser,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    reading_list = await session.scalar(
        select(ReadingList).where(ReadingList.id == list_id)
    )

    session.delete(reading_list)
    await session.commit()

    return {'message': 'Lista deletada'}


@app.post(
    '/{list_id}/items',
    status_code=HTTPStatus.CREATED,
    response_model=ReadingListResponse
)
async def add_work(
    session: Session,
    user_id: uuid.UUID,
    list_id: uuid.UUID,
    current_user: CurrentUser,
    item_data: ReadingListItemCreate,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    reading_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == current_user.id, ReadingList.id == list_id
            )
    )

    if not reading_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    item = ReadingListItem(
        work_id=item_data.work_id,
        reading_list_id=item_data.reading_list_id,
        position=item_data.position,
    )

    session.add(item)
    await session.commit()
    await session.refresh(item)

    return item


@app.patch(
    '/{list_id}/items/{item_id}',
    status_code=HTTPStatus.OK,
    response_model=ReadingListItemResponse
)
async def update_items_list(
    session: Session,
    user_id: uuid.UUID,
    list_id: uuid.UUID,
    item_id: uuid.UUID,
    current_user: CurrentUser,
    items: ReadingListItemUpdate,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    reading_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == current_user.id, ReadingList.id == list_id
        )
    )
    if not reading_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    db_items = await session.scalar(
        select(ReadingListItem).where(
            ReadingListItem.reading_list_id == list_id,
            ReadingListItem.id == item_id
        )
    )

    if not db_items:
        raise HTTPException(
            detail='Essa lista não possui itens',
            status_code=HTTPStatus.NOT_FOUND,
        )

    for k, v in items.model_dump(exclude_unset=True).items():
        setattr(db_items, k, v)

    session.add(db_items)
    await session.commit()
    await session.refresh(db_items)

    return db_items


@app.delete(
    '/{list_id}/items/{item_id}',
    status_code=HTTPStatus.OK,
)
async def delete_work(
    session: Session,
    current_user: CurrentUser,
    user_id: uuid.UUID,
    list_id: uuid.UUID,
    item_id: uuid.UUID,
    work_id: uuid.UUID,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    reading_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == current_user.id, ReadingList.id == list_id
        )
    )
    if not reading_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    item = await session.scalar(
        select(ReadingListItem).where(
            ReadingListItem.id == item_id,
            ReadingListItem.reading_list_id == list_id,
            ReadingListItem.work_id == work_id
        )
    )
    if not item:
        raise HTTPException(
            detail='Essa lista não possui itens',
            status_code=HTTPStatus.NOT_FOUND,
        )

    session.delete(item)
    await session.commit()

    return {'message': 'Obra removida'}
