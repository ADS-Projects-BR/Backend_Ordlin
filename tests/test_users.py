from http import HTTPStatus

import pytest

from backend_ordlin.schemas.userSchema import UserPublic


@pytest.mark.asyncio
async def test_create_user(client, user_data):
    response = await client.post('/api/v1/users/create/', json=user_data)
    assert response.status_code == HTTPStatus.CREATED

    assert response.json()['username'] == user_data['username']
    assert response.json()['email'] == user_data['email']


@pytest.mark.asyncio
async def test_create_user_duplicate_username(client, user):
    response = await client.post(
        '/api/v1/users/create/',
        json={
            'username': user.username,
            'email': 'different@test.com',
            'password': 'password',
        },
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json() == {
        'detail': 'O nome de Usuário já existe.',
    }


@pytest.mark.asyncio
async def test_create_user_duplicate_email(client, user):
    response = await client.post(
        '/api/v1/users/create/',
        json={
            'username': 'different',
            'email': user.email,
            'password': 'password',
        },
    )

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json() == {'detail': 'Esse Email já existe.'}


@pytest.mark.asyncio
async def test_list_user(client, user, token):
    user_schema = UserPublic.model_validate(user).model_dump(mode='json')
    response = await client.get(
        '/api/v1/users/',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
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
async def test_update_user_forbidden(client, user, token):
    response = await client.put(
        '/api/v1/users/update/00000000-0000-0000-0000-000000000000',
        headers={'Authorization': f'Bearer {token}'},
        json={},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Nao tem permissao'}


@pytest.mark.asyncio
async def test_update_user_duplicate_email_conflict(
    client, user, token, user_data
):
    create_response = await client.post(
        '/api/v1/users/create/',
        json=user_data,
    )
    assert create_response.status_code == HTTPStatus.CREATED

    response = await client.put(
        f'/api/v1/users/update/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={'email': user_data['email']},
    )

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json() == {'detail': 'Usuário ou Email já existe'}


@pytest.mark.asyncio
async def test_delete_user(client, user, token):
    response = await client.delete(
        f'/api/v1/users/delete/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Usuário deletado'}


@pytest.mark.asyncio
async def test_delete_user_forbidden(client, user, token):
    response = await client.delete(
        '/api/v1/users/delete/00000000-0000-0000-0000-000000000000',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Nao tem permissao'}
