import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Review, User, Work
from backend_ordlin.core.security import get_current_user
from backend_ordlin.schemas.ReviewSchema import (
    ListReviewResponse,
    ReviewCreate,
    ReviewResponse,
    ReviewUpdate,
)

app = APIRouter(prefix='/api/v1/reviews', tags=['reviews'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@app.get(
    '/{username}/reviews',
    status_code=HTTPStatus.OK,
    response_model=ListReviewResponse,
)
async def list_user_reviews(session: Session, username: str):
    user = await session.scalar(select(User).where(User.username == username))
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


@app.post(
    '/{work_id}',
    status_code=HTTPStatus.CREATED,
    response_model=ReviewResponse,
)
async def create_review(
    session: Session,
    current_user: CurrentUser,
    user_id: uuid.UUID,
    work_id: uuid.UUID,
    review_data: ReviewCreate,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Nao tem permissao',
        )

    work = await session.scalar(select(Work).where(Work.id == work_id))
    if not work:
        raise HTTPException(
            detail='Obra não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    review = Review(
        user_id=current_user.id,
        work_id=work_id,
        username=current_user.username,
        rating=review_data.rating,
        comment=review_data.comment,
    )

    session.add(review)
    await session.commit()
    await session.refresh(review)

    return review


@app.patch(
    '/{review_id}', status_code=HTTPStatus.OK, response_model=ReviewResponse
)
async def update_review(
    review_id: uuid.UUID,
    user_id: uuid.UUID,
    session: Session,
    current_user: CurrentUser,
    review: ReviewUpdate,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Você não tem permissão',
        )

    db_review = await session.scalar(
        select(Review).where(
            Review.user_id == current_user.id, Review.id == review_id
        )
    )

    if not db_review:
        raise HTTPException(
            detail='Avaliação não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    # põe tudo que tem em 'review' em um dicionário
    # e exclui o que não foi enviado
    for k, v in review.model_dump(exclude_unset=True).items():
        # altera o que tinha em 'review' e troca pelo 'db_review'
        setattr(db_review, k, v)

    session.add(db_review)
    await session.commit()
    await session.refresh(db_review)

    return db_review


@app.delete(
    '/{user_id}/{review_id}',
    status_code=HTTPStatus.OK,
)
async def delete_review(
    review_id: uuid.UUID,
    user_id: uuid.UUID,
    session: Session,
    current_user: CurrentUser,
):
    if current_user.id != user_id:
        raise HTTPException(
            status_code=HTTPStatus.FORBIDDEN,
            detail='Você não tem permissão',
        )

    review = await session.scalar(
        select(Review).where(
            Review.id == review_id, Review.user_id == current_user.id
        )
    )

    if not review:
        raise HTTPException(
            detail='Avaliação não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    await session.delete(review)
    await session.commit()

    return {'message': 'Avaliação deletada'}
