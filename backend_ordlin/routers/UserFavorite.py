from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import FavoriteWork, User, Work
from backend_ordlin.core.security import get_current_user
from backend_ordlin.schemas.FavoriteSchema import (
    FavoriteList,
    FavoriteWorkCreate,
    FavoriteWorkPublic,
)

app = APIRouter(prefix='/api/v1/favorite', tags=['Favorite'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@app.get('/', status_code=200, response_model=FavoriteList)
async def list_favorite(session: Session, current_user: CurrentUser):
    query = await session.scalar(
        select(FavoriteWork).where(FavoriteWork.user_id == current_user.id)
    )
    favorites = query.all()
    if not favorites:
        return []

    return favorites


@app.post('/create/', response_model=FavoriteWorkPublic)
async def create_favorite(
    favorite: FavoriteWorkCreate,
    session: Session,
    current_user: CurrentUser,
):
    favorite = await session.scalar(
        select(Work).where(Work.id == FavoriteWorkCreate.work_id)
    )

    if not favorite:
        raise HTTPException(
            HTTPStatus.NOT_FOUND,
            detail='Obra não encontrada',
        )

    query = await session.scalar(
        select(FavoriteList).where(
            FavoriteWork.user_id == current_user.id,
            FavoriteWork.work_id == favorite.work_id,
        )
    )

    if query:
        raise HTTPException(
            HTTPStatus.CONFLICT,
            detail='Essa obra já foi adicionada aos favoritos.',
        )
    new_favorite = FavoriteWork(
        user_id=current_user.id, work_id=favorite.work_id
    )

    session.add(new_favorite)
    await session.commit(new_favorite)
    await session.refresh(new_favorite)

    return new_favorite


@app.delete('/delete/{work_id}')
async def delete_favorite(
    work_id: UUID,
    session: Session,
    current_user: CurrentUser,
):
    query = await session.scalar(
        select(FavoriteWork).where(
            FavoriteWork.user_id == current_user.id,
            FavoriteWork.work_id == work_id,
        )
    )

    if not query:
        raise HTTPException(
            HTTPStatus.NOT_FOUND,
            detail='Favorito não encontrado.',
        )

    await session.delete(query)
    await session.commit()

    return {'message': 'O livro foi removido dos favoritos.'}
