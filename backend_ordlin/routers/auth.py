from http import HTTPStatus
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import Select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Usuario
from backend_ordlin.core.security import create_access_token, verifiy_password
from backend_ordlin.schemas import Token

app = APIRouter(prefix='/auth', tags=['auth'])
Session = Annotated[AsyncSession, Depends(get_session)]
Oauth2Form = Annotated[OAuth2PasswordRequestForm, Depends()]
CurrentUser = Annotated[User, Depends(get_current_user)]


async def login(
    form_dados: Oauth2Form,
    session: Session
):
   credentials = HTTPException(
        status_code=HTTPStatus.UNAUTHORIZED,
        detail='Email ou senha incorreta.'
    )
   usuario = await session.scalar(Select(Usuario).where(Usuario.email == form_dados.username))

   if not usuario:
    raise credentials
   if not verifiy_password(form_dados.password, usuario.senha):
    raise credentials
   access_token = create_access_token({'sub': usuario.email})
   return {'access_token': access_token, 'token_tipo': 'Bearer'}


@app.post('/refresh_token', response_model=Token)
async def refresh_token(user: CurrentUser):
    novo_access_token = create_access_token(data={'sub': user.email})
    return {'access_token': access_token, 'token_tipo': 'Bearer'}
