from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_session
from backend_ordlin.core.models import FeaturedWork, User, Work
from backend_ordlin.core.security import get_current_user
from backend_ordlin.schemas.FavoriteSchema import (
    TopWorkList,
    TopWorkPublic,
    TopWorkUpdateList,
)

app = APIRouter(prefix='/api/v1/users/TopWork', tags=['User_TopWork'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[User, Depends(get_current_user)]


@app.get('/', status_code=200, response_model=TopWorkList)
async def list_top_work(session: Session, current_user: CurrentUser):
    query = await session.scalars(
        select(FeaturedWork)
        .where(FeaturedWork.user_id == current_user.id)
        .order_by(FeaturedWork.position)
    )

    work = query.all()

    return {'top_work': work}


@app.put('/', status_code=200, response_model=list[TopWorkPublic])
async def update_top_work(
    data: TopWorkUpdateList, session: Session, current_user: CurrentUser
):
    work_ids = [work.work_id for work in data.top_work]
    positions = [work.position for work in data.top_work]

    # Impedir obras repetidas
    if len(work_ids) != len(set(work_ids)):
        raise HTTPException(
            status_code=422, detail='Não é permitido repetir obras.'
        )

    # Impedir posições repetidas
    if len(positions) != len(set(positions)):
        raise HTTPException(
            status_code=422, detail='Não é permitido repetir posições.'
        )

    # Verificar se as obras existem
    query = await session.scalars(select(Work.id).where(Work.id.in_(work_ids)))

    existing_works = set(query.all())

    if existing_works != set(work_ids):
        raise HTTPException(
            status_code=404, detail='Uma ou mais obras não foram encontradas.'
        )

    # Excluir o Top 5 anterior do usuário
    await session.execute(
        delete(FeaturedWork).where(FeaturedWork.user_id == current_user.id)
    )

    # Cadastrar as novas posições
    new_works = [
        FeaturedWork(
            user_id=current_user.id,
            work_id=work.work_id,
            position=work.position,
        )
        for work in data.top_work
    ]

    session.add_all(new_works)

    await session.commit()

    return new_works
