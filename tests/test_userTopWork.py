import uuid
from http import HTTPStatus

import pytest

from backend_ordlin.core.models import FeaturedWork, Work, WorkGenre
from backend_ordlin.schemas.FavoriteSchema import TopWorkPublic
from tests.test_works import WorkFactory


@pytest.mark.asyncio
async def test_list_top_work(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    featured = FeaturedWork(
        user_id=user.id,
        work_id=work.id,
        position=1,
    )
    session.add(featured)
    await session.commit()
    await session.refresh(featured)

    top_work_schema = TopWorkPublic.model_validate(featured).model_dump(
        mode='json'
    )

    response = await client.get(
        '/api/v1/users/TopWork/',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'top_work': [top_work_schema]}


@pytest.mark.asyncio
async def test_update_top_work(client, session, token):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    expected_position = 2
    response = await client.put(
        '/api/v1/users/TopWork/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'top_work': [
                {
                    'work_id': str(work.id),
                    'position': expected_position,
                }
            ]
        },
    )

    data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert len(data) == 1
    assert data[0]['work_id'] == str(work.id)
    assert data[0]['position'] == expected_position


@pytest.mark.asyncio
async def test_update_top_work_repeated_work(client, session, token):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    response = await client.put(
        '/api/v1/users/TopWork/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'top_work': [
                {'work_id': str(work.id), 'position': 1},
                {'work_id': str(work.id), 'position': 2},
            ]
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response.json() == {'detail': 'Não é permitido repetir obras.'}


@pytest.mark.asyncio
async def test_update_top_work_repeated_position(client, session, token):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    second_work = Work(
        title='Segunda Obra',
        work_type='manga',
        author='Outro Autor',
        publication_status='Completed',
        genres=WorkGenre.action,
    )
    session.add(second_work)
    await session.commit()
    await session.refresh(second_work)

    response = await client.put(
        '/api/v1/users/TopWork/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'top_work': [
                {'work_id': str(work.id), 'position': 1},
                {'work_id': str(second_work.id), 'position': 1},
            ]
        },
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response.json() == {'detail': 'Não é permitido repetir posições.'}


@pytest.mark.asyncio
async def test_update_top_work_not_found(client, token):
    response = await client.put(
        '/api/v1/users/TopWork/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'top_work': [
                {'work_id': str(uuid.uuid4()), 'position': 1},
            ]
        },
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {
        'detail': 'Uma ou mais obras não foram encontradas.'
    }
