from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Usuario
from backend_ordlin.core.security import (
    create_access_token,
    get_current_user,
    verify_password,
)
from backend_ordlin.schemas.authSchema import Token

app = APIRouter(prefix='/auth', tags=['authentication'])
Session = Annotated[AsyncSession, Depends(get_session)]
Oauth2Form = Annotated[OAuth2PasswordRequestForm, Depends()]
CurrentUser = Annotated[Usuario, Depends(get_current_user)]


@app.post('/token')
async def login(form_data: Oauth2Form, session: Session):
    credentials = HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED, detail='Email ou senha incorreta.'
    )
    user = await session.scalar(
        select(Usuario).where(Usuario.email == form_data.username)
    )

    if not user:
        raise credentials
    if not verify_password(form_data.password, user.senha_hash):
        raise credentials
    access_token = create_access_token({'sub': user.email})
    return {'access_token': access_token, 'token_type': 'Bearer'}


@app.post('/refresh_token', response_model=Token)
async def refresh_token(user: CurrentUser):
    access_token = create_access_token({'sub': user.email})
    return {'access_token': access_token, 'token_type': 'Bearer'}
