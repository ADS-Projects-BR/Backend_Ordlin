import uuid
from datetime import datetime, timezone
from http import HTTPStatus

import factory
import pytest

from backend_ordlin.core.models import Work, WorkGenre
from backend_ordlin.schemas.WorkSchema import (
    WorkDetailResponse,
    WorkListResponse,
)


class WorkFactory(factory.Factory):
    class Meta:
        model = Work

    id = factory.LazyFunction(uuid.uuid4)
    title = factory.Sequence(lambda n: f'Obra {n}')
    alternate_title = None
    work_type = 'manga'
    synopsis = factory.Faker('sentence', locale='pt_BR')
    author = factory.Faker('name', locale='pt_BR')
    artist = factory.Faker('name', locale='pt_BR')
    publication_status = 'In progress'
    total_units = 100
    unit_type = 'chapters'
    cover_url = None
    total_reviews = 0
    average_rating = None
    genres = factory.LazyFunction(lambda: next(iter(WorkGenre)))
    created_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))
    updated_at = factory.LazyFunction(lambda: datetime.now(timezone.utc))


@pytest.mark.asyncio
async def test_list_works_filters(client, session):
    genres = list(WorkGenre)
    first_genre = genres[0]
    second_genre = genres[1] if len(genres) > 1 else genres[0]

    match = WorkFactory(
        title='Frieren',
        work_type='manga',
        genres=first_genre,
        publication_status='On hiatus',
        average_rating=4.8,
        total_reviews=100,
    )
    other = WorkFactory(
        title='Solo Leveling',
        work_type='manhwa',
        genres=second_genre,
        publication_status='Completed',
        average_rating=4.2,
        total_reviews=160,
    )
    session.add_all([match, other])
    await session.commit()

    response = await client.get(
        '/api/v1/works/',
        params={
            'search': 'frieren',
            'work_type': 'manga',
            'genre': first_genre.value,
            'status': 'On hiatus',
        },
    )

    assert response.status_code == HTTPStatus.OK
    data = WorkListResponse.model_validate(response.json())
    assert [w.id for w in data.works] == [match.id]

    popular = await client.get('/api/v1/works/')
    assert [
        w.id for w in WorkListResponse.model_validate(popular.json()).works
        ] == [other.id, match.id]

    rating = await client.get('/api/v1/works/', params={'sort': 'rating'})
    assert [
        w.id for w in WorkListResponse.model_validate(rating.json()).works
        ] == [match.id, other.id]

    az = await client.get('/api/v1/works/', params={'sort': 'az'})
    assert [
        w.id for w in WorkListResponse.model_validate(az.json()).works
        ] == [match.id, other.id]


@pytest.mark.asyncio
async def test_work_detail(client, session):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    response = await client.get(f'/api/v1/works/{work.id}')

    assert response.status_code == HTTPStatus.OK
    # Converte o que tem em response para json
    # e verifica se o response bate com o modelo do schema
    data = WorkDetailResponse.model_validate(response.json())
    # Faz a mesma coisa com o 'work' gerado no conftest
    expected = WorkDetailResponse.model_validate(work)

    assert data == expected


@pytest.mark.asyncio
async def test_work_detail_not_found(client):
    # Gera um UUID novo que não existe no banco de dados
    response = await client.get(f'/api/v1/works/{uuid.uuid4()}')

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Obra não encontrada'}
