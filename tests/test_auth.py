from http import HTTPStatus

import pytest
from freezegun import freeze_time


@pytest.mark.asyncio
async def test_get_token(client, user):
    response = await client.post(
        '/auth/token',
        data={
            'username': user.email,
            'password': user.clean_password,
        },
    )
    token = response.json()
    assert response.status_code == HTTPStatus.OK
    assert token['access_token']
    assert token['token_type'] == 'Bearer'


@pytest.mark.asyncio
async def test_token_expire_after_time(client, user):
    with freeze_time('2026-12-30 12:00:00'):
        response = await client.post(
            '/auth/token',
            data={
                'username': user.email,
                'password': user.clean_password,
            },
        )
        assert response.status_code == HTTPStatus.OK
        token = response.json()['access_token']

    with freeze_time('2026-12-30 12:31:00'):
        response = await client.put(
            f'/api/v1/users/update/{user.id}',
            headers={'Authorization': f'Bearer {token}'},
            json={
                'email': 'test@gmail.com',
                'password': 'senha123',
            },
        )
        assert response.status_code == HTTPStatus.UNAUTHORIZED
        assert response.json()['detail'] == 'Token Expirado'


@pytest.mark.asyncio
async def test_token_inexistent_user(client):
    response = await client.post(
        '/auth/token',
        data={'username': 'inexistente@no_domiain.com', 'password': 'testest'},
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()['detail'] == 'Email ou senha incorreta.'


@pytest.mark.asyncio
async def test_token_incorrect_password(client, user):
    response = await client.post(
        '/auth/token',
        data={'username': user.email, 'password': 'incorrect-password'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json()['detail'] == 'Email ou senha incorreta.'


@pytest.mark.asyncio
async def test_refresh_token(client, token):
    response = await client.post(
        '/auth/refresh_token', headers={'Authorization': f'Bearer {token}'}
    )
    data = response.json()
    assert response.status_code == HTTPStatus.OK
    assert data['access_token']
    assert data['token_type'] == 'Bearer'
