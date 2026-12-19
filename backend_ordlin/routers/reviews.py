import uuid
from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_current_user, get_session
from backend_ordlin.core.models import Review, User
from backend_ordlin.schemas import ReviewResponse, ReviewUpdate

app = APIRouter(prefix='/api/v1/reviews/', tags=['reviews'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@app.patch(
    '/{review_id}',
    status_code=HTTPStatus.OK,
    response_model=ReviewResponse
)
async def update_review(
    review_id: uuid.UUID,
    session: Session,
    user: CurrentUser,
    review: ReviewUpdate,
):
    db_review = await session.scalar(
        select(Review).where(
            Review.user_id == user.id, Review.id == review_id)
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
    '/{review_id}',
    status_code=HTTPStatus.OK,
    response_model=ReviewResponse
)
async def delete_review(
    review_id: uuid.UUID,
    session: Session,
    user: CurrentUser
):
    review = session.scalar(
        select(Review).where(Review.id == review_id)
        )

    if not review:
        raise HTTPException(
            detail='Avaliação não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    session.delete(review)
    await session.commit()
    await session.refresh(review)

    return {'message': 'Avaliação deletada'}
