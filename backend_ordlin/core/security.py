from datetime import datetime, timedelta
from http import HTTPStatus
from typing import Annotated
from zoneinfo import ZoneInfo

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt import DecodeError, decode, encode
from pwdlib import PasswordHash
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import Usuario
from backend_ordlin.core.settings import Settings

pwd_context = PasswordHash.recommended()
settings = Settings()

Session = Annotated[AsyncSession, Depends(get_session)]


def get_password_hash(senha: str):
    """
     A função retorna a senha do usuário criptografada
    """
    return pwd_context.hash(senha)


def verifiy_password(senha_original: str, senha_hash: str):
    """
     A função verifica se a senha que está no banco
     é a mesma senha que o usuário digitou

    """
    return pwd_context.verify(senha_original, senha_hash)


def create_access_token(dados: dict):
    """
     A função cria um token jwt com os dados enviado no parâmetro.
     expire : pega a hora e a data de agora + o fuso horário + 30 minutos do token
     manda o expire para o dicionario em seguida faz o jwt


    """
    dados_codificados = dados.copy()
    expire = datetime.now()(tz=ZoneInfo('UTC')) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    dados_codificados.update({'exp': expire})
    jwt = encode(dados_codificados, settings.SECRET_KEY, algorithm=Settings.ALGORITHM)

    return jwt


oauth2_scheme = OAuth2PasswordBearer(tokenUrl='auth/token', refreshUrl='auth/refresh')


def get_current_user(
    session: Session,
    token: str = Depends(oauth2_scheme)

):
   """
   A função ela pega o usuário atual que esteja vinculado com esse token



   """

   credentials_exception = HTTPException(
     status_code=HTTPStatus.UNAUTHORIZED,
     detail='Não foi possível validar as credenciais',
     headers={'WWW-Authenticate': 'Bearer'}
   )
   try:
        payload = decode(
            token,
            settings.SECRET_KEY,
            algorithm=settings.ALGORITHM
        )
        email = payload.get('sub')
        if not email:
            raise credentials_exception
   except DecodeError:
     raise credentials_exception

   usuario = session.scalar(select(Usuario).where(Usuario.email == email))
   if not usuario:
      raise credentials_exception
   return usuario
