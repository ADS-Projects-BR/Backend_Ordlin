from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import FeaturedWork, User, Work
from backend_ordlin.core.security import get_current_user
from backend_ordlin.schemas.FavoriteSchema import (
    TopWorkCreate,
    TopWorkPublic,
    TopWorkUpdate,
    TopWorkList
)

app = APIRouter(prefix='/api/v1/users/TopWork', tags=['User_TopWork'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]

@app.get('/', status_code=200,response_model=TopWorkList)
async def list_top_work(
    session :Session,
    current_user: CurrentUser
):
  query = await session.scalar(select(FeaturedWork).where(FeaturedWork.user_id == current_user.id).order_by(FeaturedWork.position))
  
  work = query.all()

  return work