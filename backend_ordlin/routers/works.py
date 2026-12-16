from http import HTTPStatus
from typing import Annotated
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Obra
from backend_ordlin.core.schemas import WorkDetailResponse, WorkResponse


app = APIRouter(prefix='/api/v1/works/', tags=['works'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentWork = Annotated[]


@app.get('/', status_code=HTTPStatus.OK, response_model=WorkResponse)
async def list_works(
    session: Session,
    

    ):


@app.get('/{obra_id}', status_code=HTTPStatus.OK, response_model=WorkDetailResponse)
async def work_detail(
    session: Session,
    obra_id: uuid.UUID,
):

    obra = await session.scalar(
        select(Obra).where(Obra.id == obra_id))

    if not obra:
        raise HTTPException(
            detail='Obra não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )
    
    return obra
