import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_current_user, get_session
from backend_ordlin.core.models import ItensLista, Lista, Obra, Usuario
from backend_ordlin.schemas.WorkSchemas import (
    ReadingListCreate,
    ReadingListItemCreate,
    ReadingListItemUpdate,
    ReadingListResponse,
    ReadingListUpdate,
)

app = APIRouter(prefix='/lists', tags=['lists'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[Usuario, Depends(get_current_user)]


@app.post(
    '/',
    status_code=HTTPStatus.CREATED,
    response_model=ReadingListResponse
)
async def create_list(
    session: Session,
    user: CurrentUser,
    create_lists: ReadingListCreate,
):
    lists = Lista(
        usuario_id=Usuario.id,
        nome=Lista.nome,
        publico=Lista.publico,
    )

    session.add(lists)
    await session.commit()
    await session.refresh(lists)

    return lists


@app.patch(
    '/{list_id}',
    status_code=HTTPStatus.OK,
    response_model=ReadingListResponse
)
async def update_list(
    session: Session,
    list_id: uuid.UUID,
    user: CurrentUser,
    lists: ReadingListUpdate,
):
    db_list = await session.scalar(
        select(Lista).where(
            Lista.usuario_id == user.id, Lista.id == list_id)
    )

    if not db_list:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    for k, v in lists.model_dump(exclude_unset=True).items():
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
    lists = await session.scalar(
        select(Lista).where(Lista.id == list_id)
    )

    session.delete(lists)
    await session.commit()
    await session.refresh(lists)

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
    add_works: ReadingListItemCreate,
):
    lists = await session.scalar(
        select(Lista).where(
            Lista.usuario_id == user.id, Lista.id == list_id
            )
    )

    if not lists:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    work = ItensLista(
        list_id=list_id,
        work_id=Obra.id,
        position=ItensLista.posicao,
    )

    session.add(work)
    session.commit()
    session.refresh(work)

    return work


@app.patch(
    '/{list_id}/items{items_id}',
    status_code=HTTPStatus.OK,
    response_model='ReadingListItemResponse'
)
async def update_items_list(
    session: Session,
    list_id: uuid.UUID,
    items_id: uuid.UUID,
    user: CurrentUser,
    items: ReadingListItemUpdate,
):
    lists = await session.scalar(
        select(Lista).where(
            Lista.usuario_id == Usuario.id, Lista.id == list_id
        )
    )
    if not lists:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    db_items = await session.scalar(
        select(ItensLista).where(
            ItensLista.lista_id == list_id, ItensLista.id == items_id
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
    '/{list_id}/items{items_id}',
    status_code=HTTPStatus.OK,
    response_model='ReadingListItemResponse'
)
async def delete_work(
    session: Session,
    user: CurrentUser,
    list_id: uuid.UUID,
    items_id: uuid.UUID,
    work_id: uuid.UUID,
):
    lists = await session.scalar(
        select(Lista).where(
            Lista.usuario_id == Usuario.id, Lista.id == list_id
        )
    )
    if not lists:
        raise HTTPException(
            detail='Lista não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    items = await session.scalar(
        select(ItensLista).where(
            ItensLista.id == items_id,
            ItensLista.lista_id == list_id,
            ItensLista.obra_id == work_id
        )
    )
    if not items:
        raise HTTPException(
            detail='Essa lista não possui itens',
            status_code=HTTPStatus.NOT_FOUND,
        )

    session.delete(items)
    session.commit()
    session.refresh(items)

    return {'message': 'Obra removida'}
