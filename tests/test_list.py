import uuid
from http import HTTPStatus

import pytest

from backend_ordlin.core.models import ReadingList, ReadingListItem
from backend_ordlin.schemas.ListSchema import (
    ReadingListDetailResponse,
    ReadingListItemDetailResponse,
    ReadingListItemResponse,
    ReadingListResponse,
)
from tests.test_works import WorkFactory


@pytest.mark.asyncio
async def test_user_lists(client, session, user):
    public_list = ReadingList(user_id=user.id, name='Pública', is_public=True)
    private_list = ReadingList(
        user_id=user.id, name='Privada', is_public=False
        )
    session.add_all([public_list, private_list])
    await session.commit()

    response = await client.get(f'/api/v1/lists/{user.username}/list')

    assert response.status_code == HTTPStatus.OK
    data = ReadingListDetailResponse.model_validate(response.json())
    assert [reading_list.id for reading_list in data.lists] == [public_list.id]


@pytest.mark.asyncio
async def test_user_lists_not_found(client):
    response = await client.get(f'/api/v1/lists/{uuid.uuid4()}/list')

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuário não encontrado'}


@pytest.mark.asyncio
async def test_get_user_list_items(client, session, user):
    work = WorkFactory()
    session.add(work)
    await session.commit()
    await session.refresh(work)

    reading_list = ReadingList(
        user_id=user.id,
        name='Pública',
        is_public=True,
    )
    session.add_all([work, reading_list])
    await session.commit()
    await session.refresh(reading_list)

    item = ReadingListItem(
        reading_list_id=reading_list.id,
        work_id=work.id,
        position=1,
    )
    session.add(item)
    await session.commit()

    response = await client.get(
        f'/api/v1/lists/{user.username}/list/{reading_list.id}'
    )

    assert response.status_code == HTTPStatus.OK
    data = ReadingListItemDetailResponse.model_validate(response.json())
    assert [i.id for i in data.items] == [item.id]


@pytest.mark.asyncio
async def test_get_user_list_items_user_not_found(client):
    response = await client.get(
        f'/api/v1/lists/{uuid.uuid4()}/list/{uuid.uuid4()}'
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Usuário não encontrado'}


@pytest.mark.asyncio
async def test_get_user_list_items_list_not_found(client, session, user):
    private_list = ReadingList(
        user_id=user.id,
        name='Privada',
        is_public=False,
    )
    session.add(private_list)
    await session.commit()

    response = await client.get(
        f'/api/v1/lists/{user.username}/list/{private_list.id}'
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Lista não encontrada'}


@pytest.mark.asyncio
async def test_create_list(client, user, token):
    response = await client.post(
        '/api/v1/lists/',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={
            'name': 'Lista de Mangás',
            'description': 'Descrição',
            'is_public': True,
            'cover_url': None,
        },
    )

    assert response.status_code == HTTPStatus.CREATED
    data = ReadingListResponse.model_validate(response.json())
    assert data.name == 'Lista de Mangás'
    assert data.user_id == user.id
    assert data.is_public is True


@pytest.mark.asyncio
async def test_create_list_forbidden(client, token):
    response = await client.post(
        '/api/v1/lists/',
        params={'user_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
        json={'name': 'Lista de Mangás'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Nao tem permissao'}


@pytest.mark.asyncio
async def test_update_list(client, session, user, token):
    reading_list = ReadingList(
        user_id=user.id,
        name='Lista de Mangás',
        is_public=False,
    )
    session.add(reading_list)
    await session.commit()
    await session.refresh(reading_list)

    response = await client.patch(
        f'/api/v1/lists/{reading_list.id}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'name': 'Lista de Livros', 'is_public': True},
    )

    assert response.status_code == HTTPStatus.OK
    data = ReadingListResponse.model_validate(response.json())
    assert data.name == 'Lista de Livros'
    assert data.is_public is True


@pytest.mark.asyncio
async def test_update_list_forbidden(client, token):
    response = await client.patch(
        f'/api/v1/lists/{uuid.uuid4()}',
        params={'user_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
        json={'name': 'Lista de Livros'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Nao tem permissao'}


@pytest.mark.asyncio
async def test_update_list_not_found(client, user, token):
    response = await client.patch(
        f'/api/v1/lists/{uuid.uuid4()}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'name': 'Lista de Livros'},
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Lista não encontrada'}


@pytest.mark.asyncio
async def test_delete_list(client, session, user, token):
    reading_list = ReadingList(
        user_id=user.id,
        name='Lista de Livros',
        is_public=False,
    )
    session.add(reading_list)
    await session.commit()
    await session.refresh(reading_list)

    response = await client.delete(
        f'/api/v1/lists/{reading_list.id}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Lista deletada'}


@pytest.mark.asyncio
async def test_delete_list_forbidden(client, token):
    response = await client.delete(
        f'/api/v1/lists/{uuid.uuid4()}',
        params={'user_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Nao tem permissao'}


@pytest.mark.asyncio
async def test_add_work(client, session, user, token):
    work = WorkFactory()
    reading_list = ReadingList(
        user_id=user.id,
        name='Lista de Mangás',
        is_public=False,
    )
    session.add_all([work, reading_list])
    await session.commit()
    await session.refresh(reading_list)

    response = await client.post(
        f'/api/v1/lists/{reading_list.id}/items',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={
            'work_id': str(work.id),
            'reading_list_id': str(reading_list.id),
            'position': 1,
        },
    )

    assert response.status_code == HTTPStatus.CREATED
    assert response.status_code == HTTPStatus.CREATED
    data = ReadingListItemResponse.model_validate(response.json())
    assert data.work_id == work.id
    assert data.position == 1


@pytest.mark.asyncio
async def test_add_work_forbidden(client, token):
    response = await client.post(
        f'/api/v1/lists/{uuid.uuid4()}/items',
        params={'user_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
        json={
            'work_id': str(uuid.uuid4()),
            'reading_list_id': str(uuid.uuid4()),
            'position': 1,
        },
    )

    assert response.status_code == HTTPStatus.FORBIDDEN
    assert response.json() == {'detail': 'Nao tem permissao'}


@pytest.mark.asyncio
async def test_add_work_list_not_found(client, user, token):
    response = await client.post(
        f'/api/v1/lists/{uuid.uuid4()}/items',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={
            'work_id': str(uuid.uuid4()),
            'reading_list_id': str(uuid.uuid4()),
            'position': 1,
        },
    )

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json() == {'detail': 'Lista não encontrada'}


@pytest.mark.asyncio
async def test_update_items_list(client, session, user, token):
    work = WorkFactory()
    reading_list = ReadingList(user_id=user.id, name='Lista', is_public=False)
    session.add_all([work, reading_list])
    await session.commit()

    item = ReadingListItem(
        reading_list_id=reading_list.id, work_id=work.id, position=1
    )
    session.add(item)
    await session.commit()

    new_position = 2

    response = await client.patch(
        f'/api/v1/lists/{reading_list.id}/items/{item.id}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'position': new_position},
    )

    assert response.status_code == HTTPStatus.OK
    data = ReadingListItemResponse.model_validate(response.json())
    assert data.position == new_position


@pytest.mark.asyncio
async def test_update_items_list_errors(client, session, user, token):
    forbidden = await client.patch(
        f'/api/v1/lists/{uuid.uuid4()}/items/{uuid.uuid4()}',
        params={'user_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
        json={'position': 2},
    )
    assert forbidden.status_code == HTTPStatus.FORBIDDEN

    list_not_found = await client.patch(
        f'/api/v1/lists/{uuid.uuid4()}/items/{uuid.uuid4()}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'position': 2},
    )
    assert list_not_found.status_code == HTTPStatus.NOT_FOUND

    reading_list = ReadingList(user_id=user.id, name='Lista', is_public=False)
    session.add(reading_list)
    await session.commit()

    item_not_found = await client.patch(
        f'/api/v1/lists/{reading_list.id}/items/{uuid.uuid4()}',
        params={'user_id': str(user.id)},
        headers={'Authorization': f'Bearer {token}'},
        json={'position': 2},
    )
    assert item_not_found.status_code == HTTPStatus.NOT_FOUND


@pytest.mark.asyncio
async def test_delete_work(client, session, user, token):
    work = WorkFactory()
    reading_list = ReadingList(user_id=user.id, name='Lista', is_public=False)
    session.add_all([work, reading_list])
    await session.commit()

    item = ReadingListItem(
        reading_list_id=reading_list.id, work_id=work.id, position=1
        )
    session.add(item)
    await session.commit()

    res = await client.delete(
        f'/api/v1/lists/{reading_list.id}/items/{item.id}',
        params={'user_id': str(user.id), 'work_id': str(work.id)},
        headers={'Authorization': f'Bearer {token}'},
    )
    assert res.status_code == HTTPStatus.OK
    assert res.json() == {'message': 'Obra removida'}


@pytest.mark.asyncio
async def test_delete_work_errors(client, session, user, token):
    reading_list = ReadingList(user_id=user.id, name='Lista', is_public=False)
    session.add(reading_list)
    await session.commit()

    forbidden = await client.delete(
        f'/api/v1/lists/{uuid.uuid4()}/items/{uuid.uuid4()}',
        params={'user_id': str(uuid.uuid4()), 'work_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
    )
    list_not_found = await client.delete(
        f'/api/v1/lists/{uuid.uuid4()}/items/{uuid.uuid4()}',
        params={'user_id': str(user.id), 'work_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
    )
    item_not_found = await client.delete(
        f'/api/v1/lists/{reading_list.id}/items/{uuid.uuid4()}',
        params={'user_id': str(user.id), 'work_id': str(uuid.uuid4())},
        headers={'Authorization': f'Bearer {token}'},
    )

    assert forbidden.status_code == HTTPStatus.FORBIDDEN
    assert list_not_found.status_code == HTTPStatus.NOT_FOUND
    assert item_not_found.status_code == HTTPStatus.NOT_FOUND
    assert item_not_found.json() == {'detail': 'Essa lista não possui itens'}
