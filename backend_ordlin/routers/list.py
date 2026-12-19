import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_current_user, get_session
from backend_ordlin.core.models import ReadingList, ReadingListItem, User, Work
from backend_ordlin.schemas.WorkSchemas import (
    ReadingListCreate,
    ReadingListItemCreate,
    ReadingListItemUpdate,
    ReadingListResponse,
    ReadingListUpdate,
)

app = APIRouter(prefix='/lists', tags=['lists'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@app.post(
    '/',
    status_code=HTTPStatus.CREATED,
    response_model=ReadingListResponse
)
async def create_list(
    session: Session,
    user: CurrentUser,
    reading_list_data: ReadingListCreate,
):
    reading_list = ReadingList(
        user_id=User.id,
        name=ReadingList.name,
        is_public=ReadingList.is_public,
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
    list_id: uuid.UUID,
    user: CurrentUser,
    reading_list_data: ReadingListUpdate,
):
    db_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == user.id, ReadingList.id == list_id)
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
    response_model=ReadingListResponse
)
async def delete_list(
    session: Session,
    list_id: uuid.UUID,
    user: CurrentUser,
):
    reading_list = await session.scalar(
        select(ReadingList).where(ReadingList.id == list_id)
    )

    session.delete(reading_list)
    await session.commit()
    await session.refresh(reading_list)

    return {'message': 'Lista deletada'}


@app.post(
    '/{list_id}/items',
    status_code=HTTPStatus.CREATED,
    response_model=ReadingListResponse
)
async def add_work(
    session: Session,
    list_id: uuid.UUID,
    user: CurrentUser,
    item_data: ReadingListItemCreate,
):
    reading_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == user.id, ReadingList.id == list_id
            )
    )

    if not reading_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    item = ReadingListItem(
        reading_list_id=list_id,
        work_id=Work.id,
        position=ReadingListItem.position,
    )

    session.add(item)
    session.commit()
    session.refresh(item)

    return item


@app.patch(
    '/{list_id}/items{item_id}',
    status_code=HTTPStatus.OK,
    response_model='ReadingListItemResponse'
)
async def update_items_list(
    session: Session,
    list_id: uuid.UUID,
    item_id: uuid.UUID,
    user: CurrentUser,
    items: ReadingListItemUpdate,
):
    reading_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == User.id, ReadingList.id == list_id
        )
    )
    if not reading_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    db_items = await session.scalar(
        select(ReadingListItem).where(
            ReadingListItem.reading_list_id == list_id, ReadingListItem.id == item_id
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
    session.commit()
    session.refresh(db_items)

    return db_items


@app.delete(
    '/{list_id}/items{item_id}',
    status_code=HTTPStatus.OK,
    response_model='ReadingListItemResponse'
)
async def delete_work(
    session: Session,
    user: CurrentUser,
    list_id: uuid.UUID,
    item_id: uuid.UUID,
    work_id: uuid.UUID,
):
    reading_list = await session.scalar(
        select(ReadingList).where(
            ReadingList.user_id == User.id, ReadingList.id == list_id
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
    session.commit()
    session.refresh(item)

    return {'message': 'Obra removida'}
