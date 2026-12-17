import uuid
from http import HTTPStatus
from typing import Annotated, Literal

from backend_ordlin.core.schemas import (
    WorkDetailResponse,
    WorkListResponse,
    ListReviewResponse,
)
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_current_user, get_session
from backend_ordlin.core.models import Avaliacoes, GeneroObra, Obra, Usuario

app = APIRouter(prefix='/api/v1/works/', tags=['works'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[Usuario, Depends(get_current_user)]


@app.get('/', status_code=HTTPStatus.OK, response_model=WorkListResponse)
async def list_works(
    session: Session,
    search: str | None = None,
    genero: GeneroObra | None = None,
    status: Literal[
        'Em andamento', 'Completo', 'Em hiato'
        ] | None = None
    ):
    if search and search.strip():
        termo = f'%{search.strip()}%'
        resultado_search = await session.scalars(
            select(Obra).where(Obra.titulo.ilike(termo))
            )
        explorar_obras = resultado_search.all()
        return WorkListResponse(obras=explorar_obras)

    if genero is not None:
        resultado_genero = await session.scalars(
            select(Obra).where(Obra.generos == genero)
            )
        explorar_obras = resultado_genero.all()
        return WorkListResponse(obras=explorar_obras)

    if status is not None:
        resultado_status = await session.scalars(
            select(Obra).where(Obra.status_publicacao == status)
        )
        explorar_obras = resultado_status.all()
        return WorkListResponse(obras=explorar_obras)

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


@app.get(
    '/{obra_id}/reviews',
    status_code=HTTPStatus.OK,
    response_model=ListReviewResponse,
)
async def read_reviews(
    session: Session,
    obra_id: uuid.UUID,
):

    resultado = await session.scalars(
        select(Avaliacoes).where(Avaliacoes.obra_id == obra_id)
        )
    avaliacoes = resultado.all()

    return ListReviewResponse(avaliacoes=avaliacoes)
