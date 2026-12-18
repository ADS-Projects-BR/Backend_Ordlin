from http import HTTPStatus

import pytest

from backend_ordlin.schemas.userSchema import UserPublic


@pytest.mark.asyncio
async def test_create_user(client, user_data):
    response = await client.post('/api/v1/users/create_user', json=user_data)
    assert response.status_code == HTTPStatus.CREATED

    assert response.json()['username'] == user_data['username']
    assert response.json()['email'] == user_data['email']


@pytest.mark.asyncio
async def test_list_user(client, user, token):
    user_schema = UserPublic.model_validate(user).model_dump(mode='json')
    response = await client.get(
        '/api/v1/users/',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK, response.json()
    assert response.json() == {'users': [user_schema]}


@pytest.mark.asyncio
async def test_update_user(client, user, token, user_data):
    response = await client.put(
        f'/api/v1/users/update/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json=user_data,
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json()['username'] == user_data['username']
    assert response.json()['email'] == user_data['email']


@pytest.mark.asyncio
async def test_delete_user(client, user, token):
    response = await client.delete(
        f'/api/v1/users/delete/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'Mensagem': 'Usuário deletado'}
