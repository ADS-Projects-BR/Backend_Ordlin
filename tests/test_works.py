import uuid
from http import HTTPStatus

import pytest

from backend_ordlin.schemas.ReviewSchema import (
    ListReviewResponse,
    ReviewResponse,
)
from backend_ordlin.schemas.WorkSchema import WorkDetailResponse


@pytest.mark.asyncio
async def test_work_detail(client, work):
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
