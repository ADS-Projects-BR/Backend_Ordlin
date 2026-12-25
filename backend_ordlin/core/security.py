from datetime import datetime, timedelta
from http import HTTPStatus
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt import DecodeError, ExpiredSignatureError, decode, encode
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import User
from backend_ordlin.core.settings import Settings

pwd_context = PasswordHash.recommended()
settings = Settings()

Session = Annotated[AsyncSession, Depends(get_session)]


def get_password_hash(password: str):
    """Retorna a senha criptografada usando o algoritmo configurado."""
    return pwd_context.hash(password)


def verify_password(original_password: str, password_hash: str):
    """Verifica se a senha original corresponde ao hash armazenado."""
    return pwd_context.verify(original_password, password_hash)


def create_access_token(data: dict):
    """Cria um token JWT de acesso com tempo de expiracao."""
    encoded_data = data.copy()
    expire = datetime.now(tz=ZoneInfo('UTC')) + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    encoded_data.update({'exp': expire})
    jwt = encode(
        encoded_data, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )

    return jwt


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl='/auth/token', refreshUrl='/auth/refresh_token'
)


async def get_current_user(
    session: Session, token: str = Depends(oauth2_scheme)
):
    """Retorna o usuario autenticado pelo token bearer."""
    credentials_exception = HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED,
        detail='Não foi possível validar as credenciais',
        headers={'WWW-Authenticate': 'Bearer'},
    )
    try:
        payload = decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        email = payload.get('sub')
        if not email:
            raise credentials_exception
    except DecodeError:
        raise credentials_exception
    except ExpiredSignatureError:
        raise HTTPException(
            status_code=HTTPStatus.UNAUTHORIZED,
            detail='Token Expirado',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    user = await session.scalar(select(User).where(User.email == email))
    if not user:
        raise credentials_exception
    return user
