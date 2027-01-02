import uuid
from http import HTTPStatus

import pytest

from backend_ordlin.schemas.FavoriteSchema import FavoriteWorkPublic
from tests.test_works import WorkFactory


@pytest.mark.asyncio
async def test_create_favorito(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    response = await client.post(
        '/api/v1/favorite/create/',
        headers={'Authorization': f'Bearer {token}'},
        json={'work_id': str(work.id)},
    )
    data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert data['work_id'] == str(work.id)
    assert data['user_id'] == str(user.id)


@pytest.mark.asyncio
async def test_create_favorite_work_not_found(client, token):
    response = await client.post(
        '/api/v1/favorite/create/',
        headers={'Authorization': f'Bearer {token}'},
        json={'work_id': str(uuid.uuid4())},
    )
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Obra não encontrada'}


@pytest.mark.asyncio
async def test_create_favorite_already_exists(client, token, favorite_work):
    response = await client.post(
        '/api/v1/favorite/create/',
        headers={'Authorization': f'Bearer {token}'},
        json={'work_id': str(favorite_work.work_id)},
    )
    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {
        'detail': 'Essa obra já foi adicionada aos favoritos.'
    }


@pytest.mark.asyncio
async def test_list_favorite_works(client, token, favorite_work):
    favorite_schema = FavoriteWorkPublic.model_validate(
        favorite_work
    ).model_dump(mode='json')
    response = await client.get(
        '/api/v1/favorite/',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'favorites': [favorite_schema]}


@pytest.mark.asyncio
async def test_deletar_favorite_work(client, token, favorite_work):
    response = await client.delete(
        f'/api/v1/favorite/delete/{favorite_work.work_id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {
        'message': 'O livro foi removido dos favoritos.'
    }


@pytest.mark.asyncio
async def test_delete_favorite_not_found(client, token):
    response = await client.delete(
        f'/api/v1/favorite/delete/{uuid.uuid4()}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Favoritos não encontrado.'}
