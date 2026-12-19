import factory
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from testcontainers.postgres import PostgresContainer

from backend_ordlin.core.app import app
from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Base, User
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
