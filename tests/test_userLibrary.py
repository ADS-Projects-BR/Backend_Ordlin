import uuid
from http import HTTPStatus

import pytest

from backend_ordlin.core.models import LibraryStatus, UserLibrary
from backend_ordlin.schemas.LibrarySchema import LibraryPublic
from tests.test_works import WorkFactory


@pytest.mark.asyncio
async def test_list_library_empty(client, token):
    response = await client.get(
        '/api/v1/Userlibrary/list_library/',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_library(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    library_entry = UserLibrary(
        user_id=user.id,
        work_id=work.id,
        status=LibraryStatus.reading,
    )
    session.add(library_entry)
    await session.commit()
    await session.refresh(library_entry)
    library_schema = LibraryPublic.model_validate(library_entry).model_dump(
        mode='json'
    )

    response = await client.get(
        '/api/v1/Userlibrary/list_library/',
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == [library_schema]


@pytest.mark.asyncio
async def test_create_user_library(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    response = await client.post(
        '/api/v1/Userlibrary/create/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'work_id': str(work.id),
            'status': 'reading',
        },
    )
    data = response.json()
    assert response.status_code == HTTPStatus.CREATED
    assert data['user_id'] == str(user.id)
    assert data['work_id'] == str(work.id)
    assert data['status'] == 'reading'


@pytest.mark.asyncio
async def test_create_user_library_not_found(client, token):
    response = await client.post(
        '/api/v1/Userlibrary/create/',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'work_id': str(uuid.uuid4()),
            'status': 'reading',
        },
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Obra não encontrada'}


@pytest.mark.asyncio
async def test_delete_user_library(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    library_entry = UserLibrary(
        user_id=user.id,
        work_id=work.id,
        status=LibraryStatus.reading,
    )
    session.add(library_entry)
    await session.commit()
    response = await client.delete(
        f'/api/v1/Userlibrary/delete/{library_entry.work_id}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'O livro foi deletado'}


@pytest.mark.asyncio
async def test_delete_library_not_found(client, token):
    response = await client.delete(
        f'/api/v1/Userlibrary/delete/{uuid.uuid4()}',
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Permissão negada'}


@pytest.mark.asyncio
async def test_update_user_library(client, session, token, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    library_entry = UserLibrary(
        user_id=user.id,
        work_id=work.id,
        status=LibraryStatus.reading,
    )
    session.add(library_entry)
    await session.commit()
    response = await client.patch(
        f'/api/v1/Userlibrary/update/{library_entry.work_id}',
        json={'status': LibraryStatus.abandoned.value},
        headers={'Authorization': f'Bearer {token}'},
    )
    assert response.status_code == HTTPStatus.OK
    assert response.json()['status'] == LibraryStatus.abandoned.value
