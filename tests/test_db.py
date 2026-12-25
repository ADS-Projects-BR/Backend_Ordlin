import pytest
from sqlalchemy import select

from backend_ordlin.core.models import User


@pytest.mark.asyncio
async def test_create_user(session, mock_db_time):
    with mock_db_time(model=User) as time:
        user = User(
            username='test',
            email='test@test.com',
            hashed_password='hash_password_test',
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)
        user = await session.scalar(
            select(User).where(User.username == 'test')
        )

        assert user.username == 'test'
        assert user.email == 'test@test.com'
        assert user.hashed_password == 'hash_password_test'
        assert user.created_at == time
        assert user.updated_at == time


@pytest.mark.asyncio
async def test_update_user(session, mock_db_time):
    with mock_db_time(model=User):
        user = User(
            username='test',
            email='test@test.com',
            hashed_password='hash_password_test',
        )

        session.add(user)
        await session.commit()
        await session.refresh(user)
        user_update = await session.scalar(
            select(User).where(User.username == 'test')
        )
        user_update.username = 'eduardo'
        user_update.email = 'eduardo@test.com'
        user_update.hashed_password = 'hash_password_eduardo'
        await session.commit()
        await session.refresh(user_update)
        user = await session.scalar(
            select(User).where(User.username == 'eduardo')
        )
        assert user.username == 'eduardo'
        assert user.email == 'eduardo@test.com'
        assert user.hashed_password == 'hash_password_eduardo'


@pytest.mark.asyncio
async def test_delete_user(session, mock_db_time):
    with mock_db_time(model=User):
        user = User(
            username='test',
            email='test@test.com',
            hashed_password='hash_password_test',
        )
        session.add(user)
        await session.commit()
        await session.delete(user)
        await session.commit()
        user = await session.scalar(
            select(User).where(User.username == 'test')
        )
        assert user is None
