import uuid
from http import HTTPStatus
from typing import Annotated

from backend_ordlin.core.schemas import (
    WorkDetailResponse,
    WorkListResponse,
)
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Obra

app = APIRouter(prefix='/api/v1/works/', tags=['works'])
Session = Annotated[AsyncSession, Depends(get_session)]


@app.get('/', status_code=HTTPStatus.OK, response_model=WorkListResponse)
async def list_works(session: Session):
    # Transforma o resultado de obras em uma lista
    obras = await session.scalars(select(Obra))
    explorar_obras = obras.all()

    # Envia a lista para o schema WorkListResponse
    return WorkListResponse(obras=explorar_obras)


@app.get(
    '/{obra_id}', status_code=HTTPStatus.OK, response_model=WorkDetailResponse
)
async def work_detail(
    session: Session,
    obra_id: uuid.UUID,
):

    obra = await session.scalar(select(Obra).where(Obra.id == obra_id))

    if not obra:
        raise HTTPException(
            detail='Obra não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    return obra
