import uuid
from datetime import datetime, timezone
from http import HTTPStatus

import factory
import pytest

from backend_ordlin.core.models import Review
from backend_ordlin.schemas.ReviewSchema import (
    ListReviewResponse,
    ReviewResponse,
)
from tests.test_works import WorkFactory


class ReviewFactory(factory.Factory):
    class Meta:
        model = Review

    id = factory.LazyFunction(uuid.uuid4)
    user_id = factory.LazyFunction(uuid.uuid4)
    work_id = factory.LazyFunction(uuid.uuid4)
    username = factory.Faker('user_name')
    rating = factory.Faker('random_int', min=1, max=5)
    comment = factory.Faker('text', max_nb_chars=500)
    created_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    updated_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))


@pytest.mark.asyncio
async def test_read_work_reviews(client, session, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    review = ReviewFactory(
        user_id=user.id,
        work_id=work.id,
    )
    session.add(review)
    session.commit()
    session.refresh(review)

    response = await client.get(f'/api/v1/works/{work.id}/reviews')

    assert response.status_code == HTTPStatus.OK
    data = ListReviewResponse.model_validate(response.json())

    # Garante que tem só uma review na lista reviews do schema
    assert len(data.reviews) == 1
    assert data.reviews[0] == ReviewResponse.model_validate(review)


@pytest.mark.asyncio
async def test_user_reviews(client, session, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    review = ReviewFactory(
        user_id=user.id,
        work_id=work.id,
    )
    session.add(review)
    session.commit()
    session.refresh(review)

    response = await client.get(f'/api/v1/reviews/{user.username}/reviews')

    assert response.status_code == HTTPStatus.OK
    data = ListReviewResponse.model_validate(response.json())

    # Garante que tem só uma review na lista reviews do schema.
    assert len(data.reviews) == 1
    assert data.reviews[0] == ReviewResponse.model_validate(review)


@pytest.mark.asyncio
async def test_user_reviews_not_found(client):
    response = await client.get('/api/v1/reviews/user_not_exist/reviews')

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuário não encontrado'}


@pytest.mark.asyncio
async def test_create_review(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    response = await client.post(
        f'/api/v1/reviews/{work.id}',
        headers={'Authorization': f'Bearer {token}'},
        params={'user_id': str(user.id)},
        json={
            'rating': 5,
            'comment': 'Mudou minha vida',
        },
    )

    new_review = response.json()

    assert response.status_code == HTTPStatus.CREATED
    data = ReviewResponse.model_validate(response.json())

    assert data.work_id == work.id
    assert data.username == user.username
    assert data.rating == new_review['rating']
    assert data.comment == new_review['comment']


@pytest.mark.asyncio
async def test_create_review_forbidden(client, session, token):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    other_user_id = uuid.uuid4()

    response = await client.post(
        f'/api/v1/reviews/{work.id}',
        params={'user_id': str(other_user_id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'rating': 5, 'comment': 'Mudou minha vida'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Nao tem permissao'}


@pytest.mark.asyncio
async def test_work_not_found_for_review(client, token, user):
    response = await client.post(
        f'/api/v1/reviews/{uuid.uuid4()}',
        headers={'Authorization': f'Bearer {token}'},
        params={'user_id': str(user.id)},
        json={'rating': 5, 'comment': 'Mudou minha vida'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Obra não encontrada'}


@pytest.mark.asyncio
async def test_update_review(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    expected_rating = 4
    review = ReviewFactory(
        user_id=user.id,
        work_id=work.id,
        rating=expected_rating,
        comment='Queria que mudasse minha vida',
    )
    session.add(review)
    await session.commit()
    await session.refresh(review)

    response = await client.patch(
        f'/api/v1/reviews/{review.id}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'comment': 'Atualizado'},
    )

    assert response.status_code == HTTPStatus.OK
    data = ReviewResponse.model_validate(response.json())

    assert data.id == review.id
    assert data.comment == 'Atualizado'
    assert data.rating == expected_rating


@pytest.mark.asyncio
async def test_update_review_forbidden(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    review = ReviewFactory(
        user_id=user.id,
        work_id=work.id,
        rating=4,
        comment='Queria que mudasse minha vida',
    )
    session.add(review)
    await session.commit()

    other_user_id = uuid.uuid4()

    response = await client.patch(
        f'/api/v1/reviews/{review.id}',
        params={'user_id': str(other_user_id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'comment': 'Sem permissão'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Você não tem permissão'}


@pytest.mark.asyncio
async def test_update_review_not_found(client, token, user):
    response = await client.patch(
        f'/api/v1/reviews/{uuid.uuid4()}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'comment': 'Atualizado'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Avaliação não encontrada'}


@pytest.mark.asyncio
async def test_delete_review(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    review = ReviewFactory(
        user_id=user.id,
        work_id=work.id,
    )
    session.add(review)
    await session.commit()

    response = await client.delete(
        f'/api/v1/reviews/{user.id}/{review.id}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Avaliação deletada'}


@pytest.mark.asyncio
async def test_delete_review_forbidden(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    review = ReviewFactory(
        user_id=user.id,
        work_id=work.id,
    )
    session.add(review)
    await session.commit()

    other_user_id = uuid.uuid4()

    response = await client.delete(
        f'/api/v1/reviews/{other_user_id}/{review.id}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Você não tem permissão'}


@pytest.mark.asyncio
async def test_delete_review_not_found(client, token, user):
    response = await client.delete(
        f'/api/v1/reviews/{user.id}/{uuid.uuid4()}',
        headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Avaliação não encontrada'}
