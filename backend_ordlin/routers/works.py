import uuid
from http import HTTPStatus
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Review, WorkGenre, Work, User
from backend_ordlin.core.security import get_current_user
from backend_ordlin.schemas.WorkSchemas import (
    ListReviewResponse,
    ReviewCreate,
    ReviewResponse,
    WorkDetailResponse,
    WorkLimit,
    WorkListResponse,
)

app = APIRouter(prefix='/api/v1/works', tags=['works'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@app.get('/', status_code=HTTPStatus.OK, response_model=WorkListResponse)
async def list_works(
    session: Session,
    search: str | None = None,
    work_type: Literal['manga', 'manhwa', 'manhua', 'book']
    | None = None,
    genre: WorkGenre | None = None,
    status: Literal['In progress', 'Completed', 'On hiatus']
    | None = None,
    work_pagination: Annotated[WorkLimit, Query()] = WorkLimit
):
    statement = select(Work)

    if search and search.strip():
        search_term = f'%{search.strip()}%'
        statement = statement.where(
                Work.title.ilike(search_term)
                | Work.alternate_title.ilike(search_term)
                | Work.author.ilike(search_term)
                | Work.artist.ilike(search_term)
            )

    if work_type is not None:
        statement = statement.where(Work.work_type == work_type)

    if genre is not None:
        statement = statement.where(Work.genres == genre)

    if status is not None:
        statement = statement.where(Work.publication_status == status)

    # Calcula quantas obras pular a cada página
    # Ex: na página 3 vai pular 24 obras e começar na 25
    offset = (work_pagination.page - 1) * work_pagination.limit
    # Adiciona duas regras no smts
    # offset: diz quantas obras pular
    # limit: pega o limit no schema WorkLimit (12) e limita as obras por página
    statement = statement.offset(offset).limit(work_pagination.limit)
    # resultado: Filtra tudo especificado em Obra
    # explorar_obras: Guarda todas as tabelas que atendem aos filtros
    result = await session.scalars(select(statement))
    filtered_works = result.all()

    # Retorna uma lista usando obras dentro do schema WorkListResponse
    return WorkListResponse(works=filtered_works)


@app.get(
    '/{work_id}', status_code=HTTPStatus.OK, response_model=WorkDetailResponse
)
async def work_detail(
    session: Session,
    work_id: uuid.UUID,
):

    work = await session.scalar(select(Work).where(Work.id == work_id))

    if not work:
        raise HTTPException(
            detail='Obra não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    return work


@app.get(
    '/{work_id}/reviews',
    status_code=HTTPStatus.OK,
    response_model=ListReviewResponse,
)
async def read_reviews(session: Session, work_id: uuid.UUID):

    result = await session.scalars(
        select(Review).where(Review.work_id == work_id)
        )
    reviews = result.all()

    return ListReviewResponse(reviews=reviews)


@app.post(
    '/{work_id}/reviews',
    status_code=HTTPStatus.CREATED,
    response_model=ReviewResponse,
)
async def create_review(
    session: Session,
    user: CurrentUser,
    work_id: uuid.UUID,
    review_data: ReviewCreate
):
    work = await session.scalar(select(Work).where(Work.id == work_id))
    if not work:
        raise HTTPException(
            detail='Essa não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    review = Review(
        user_id=user.id,
        work_id=work_id,
        username=user.username,
        rating=review_data.rating,
        comment=review_data.comment,
    )

    session.add(review)
    await session.commit()
    await session.refresh(review)

    return review
