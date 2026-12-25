from contextlib import contextmanager
from datetime import datetime, timezone

import factory
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from testcontainers.postgres import PostgresContainer

from backend_ordlin.core.app import app
from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import (
    Base,
    FavoriteWork,
    User,
    Work,
    WorkGenre,
)
from backend_ordlin.core.security import get_password_hash
from backend_ordlin.core.settings import Settings


@pytest_asyncio.fixture(scope='session')
async def engine():
    with PostgresContainer('postgres:16', driver='psycopg') as postgres:
        engine = create_async_engine(
            postgres.get_connection_url(),
        )
        try:
            yield engine
        finally:
            await engine.dispose()


@pytest_asyncio.fixture
async def session(engine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSession(
        engine,
        expire_on_commit=False,
    ) as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client(session):
    """
    Substitui a dependência get_session original pela sessão do
    banco de dados de teste.

    Assim, as rotas utilizam o PostgreSQL do Testcontainers,
    em vez do banco configurado na aplicação.

    Ao finalizar os testes, remove a substituição.
    """

    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override

    try:
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url='http://test',
        ) as client:
            yield client
    finally:
        app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def token(client, user):
    response = await client.post(
        '/auth/token',
        data={'username': user.email, 'password': user.clean_password},
    )
    return response.json()['access_token']


@pytest_asyncio.fixture
async def user(session):
    password = 'password'

    user = UserFactory(
        hashed_password=get_password_hash(password),
    )

    session.add(user)
    await session.commit()
    await session.refresh(user)
    # armazena a senha original sem criptografia
    user.clean_password = password

    return user


@pytest.fixture
def settings():
    return Settings()


class UserFactory(factory.Factory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f'user{n}')

    email = factory.LazyAttribute(lambda obj: f'{obj.username}@test.com')

    hashed_password = factory.LazyAttribute(
        lambda obj: get_password_hash(obj.username)
    )


@pytest.fixture
def user_data():
    return {
        'username': 'taina',
        'email': 'taina@test.com',
        'password': '123456',
    }


@contextmanager
def _mock_db_time(
    model,
    time=datetime(2026, 12, 28, tzinfo=timezone.utc),
):
    # Isso roda automaticamente antes de um insert e cria um horário falso
    # O target é o objeto que está prestes a ser salvo (ex: User)
    def fake_time_hook(mapper, connection, target):
        # Troca as datas reais pela data falsa do teste
        # evitando falha por diferença de segundos.
        # O `hasattr` evita erro se a tabela não tiver algum desses dois campos
        if hasattr(target, 'created_at'):
            target.created_at = time

        if hasattr(target, 'updated_at'):
            target.updated_at = time

    event.listen(model, 'before_insert', fake_time_hook)

    try:
        yield time
    finally:
        event.remove(model, 'before_insert', fake_time_hook)


@pytest.fixture
def mock_db_time():
    return _mock_db_time


@pytest_asyncio.fixture
async def work(session):
    work = Work(
        title='Obra Teste',
        work_type='manga',
        author='Autor Teste',
        publication_status='In progress',
        genres=WorkGenre.fantasy,
    )
    session.add(work)
    await session.commit()
    await session.refresh(work)
    return work


@pytest_asyncio.fixture
async def favorite_work(session, user, work):
    favorite = FavoriteWork(user_id=user.id, work_id=work.id)
    session.add(favorite)
    await session.commit()
    await session.refresh(favorite)
    return favorite
