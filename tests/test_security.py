import uuid
from http import HTTPStatus

import pytest
from jwt import decode

from backend_ordlin.core.security import (
    create_access_token,
    get_password_hash,
    verify_password,
)


def test_jwt(settings):
    data = {'test': 'test'}
    token = create_access_token(data)
    decoded = decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )
    assert decoded['test'] == data['test']


@pytest.mark.asyncio
async def test_jwt_invalid_token(client):
    response = await client.delete(
        f'/api/v1/users/delete/{uuid.uuid4()}',
        headers={'Authorization': 'Bearer invalid_token'},
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {
        'detail': 'Não foi possível validar as credenciais'
    }


@pytest.mark.asyncio
async def test_jwt_without_subject(client):
    token = create_access_token({'token': 'without-subject'})

    response = await client.delete(
        f'/api/v1/users/delete/{uuid.uuid4()}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {
        'detail': 'Não foi possível validar as credenciais'
    }


@pytest.mark.asyncio
async def test_jwt_with_nonexistent_user(client):
    token = create_access_token({'sub': 'inexistent@test.com'})

    response = await client.delete(
        f'/api/v1/users/delete/{uuid.uuid4()}',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {
        'detail': 'Não foi possível validar as credenciais'
    }


def test_get_password_hash():
    password = 'senha1223'
    password_hash = get_password_hash(password)
    assert verify_password(password, password_hash)
    assert not verify_password('12321', password_hash)


def test_verify_password():
    password = 'agorakapakapa123'
    password_hash = get_password_hash(password)
    assert verify_password(password, password_hash)
    assert not verify_password('11111', password_hash)
