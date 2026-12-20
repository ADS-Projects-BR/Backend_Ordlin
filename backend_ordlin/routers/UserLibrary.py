from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import User, UserLibrary, Work
from backend_ordlin.core.security import (
    get_current_user,
)
from backend_ordlin.schemas.LibrarySchema import (
    LibraryCreate,
    LibraryPublic,
    LibraryUpdate,
)

app = APIRouter(prefix='/api/v1/Userlibrary', tags=['Library'])
Session = Annotated(AsyncSession, Depends(get_session))
Current_user = Annotated(User, Depends(get_current_user))


@app.get('/list_library/', status_code=200, response_model=list[LibraryPublic])
async def list_library(session: Session, current_user: Current_user):

    query = await session.scalars(
        select(UserLibrary).where(UserLibrary.user_id == current_user.id)
    )
    library = query.all()
    if not library:
        return []

    return library


@app.post('/create_library/', status_code=201, response_model=LibraryPublic)
async def create_library(
    library: LibraryCreate, session: Session, current_user: Current_user
):
    work = await session.scalar(select(Work).where(Work.id == library.work_id))

    if not work:
        raise HTTPException(HTTPStatus.NOT_FOUND, detail='Obra não encontrada')
    query = await session.scalar(
        select(UserLibrary).where(
            UserLibrary.user_id == current_user.id,
            UserLibrary.work_id == library.work_id,
        )
    )
    if query:
        raise HTTPException(
            HTTPStatus.CONFLICT,
            detail='Essa obra já está na sua biblioteca',
        )
    new_library = UserLibrary(
        user_id=current_user.id, work_id=library.work_id, status=library.status
    )
    session.add(new_library)
    await session.commit(new_library)
    await session.refresh(new_library)

    return new_library


@app.patch('/update/{work_id}', response_model=LibraryPublic)
async def update_library(
    library: LibraryUpdate,
    work_id: UUID,
    session: Session,
    current_user: Current_user,
):
    query = await session.scalar(
        select(UserLibrary).where(
            UserLibrary.user_id == current_user.id,
            UserLibrary.work_id == work_id,
        )
    )
    if not query:
        raise HTTPException(
            status_code=HTTPStatus.NOT_FOUND,
            detail='Obra não encontrada na biblioteca.',
        )
    query.status = library.status
    await session.commit(query)
    await session.refresh(query)
    return query


@app.delete('/delete/{work_id}')
async def delete(work_id: UUID, session: Session, current_user: Current_user):
    query = await session.scalar(
        select(UserLibrary).where(
            UserLibrary.user_id == current_user.id,
            UserLibrary.work_id == work_id,
        )
    )
    if not query:
        raise HTTPException(HTTPStatus.FORBIDDEN, detail='Permissão negada')
    await session.delete(query)
    await session.commit()

    return {'message': 'O livro foi deletado'}
