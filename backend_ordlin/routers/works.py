import uuid
from http import HTTPStatus
from typing import Annotated, Literal

from backend_ordlin.core.schemas import (
    ListReviewResponse,
    ReviewCreate,
    ReviewResponse,
    ReviewUpdate,
    WorkDetailResponse,
    WorkLimit,
    WorkListResponse,
)
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend_ordlin.core.database import get_current_user, get_session
from backend_ordlin.core.models import Avaliacoes, GeneroObra, Obra, Usuario

app = APIRouter(prefix='/api/v1/works/', tags=['works'])
Session = Annotated[AsyncSession, Depends(get_session)]
CurrentUser = Annotated[Usuario, Depends(get_current_user)]


@app.get('/', status_code=HTTPStatus.OK, response_model=WorkListResponse)
async def list_works(
    session: Session,
    search: str | None = None,
    tipo: Literal['manga', 'manhwa', 'manhua', 'livro'] | None = None,
    genero: GeneroObra | None = None,
    status: Literal[
        'Em andamento', 'Completo', 'Em hiato'
        ] | None = None,
    # '= WorkLimit()' adiciona um padrão para quando a pagina não está na url
    limit_works: Annotated[WorkLimit, Query()] = WorkLimit(),
    ):
    # Essa variável guarda a tabela o obras inteira e permite juntar os filtos
    # sem isso seria necessário retornar o resultados dos filtro em todos os if
    smts = select(Obra)

    if search and search.strip():
        termo = f'%{search.strip()}%'
        smts = smts.where(
                Obra.titulo.ilike(termo)
                | Obra.titulo_alternativo.ilike(termo)
                | Obra.autor.ilike(termo)
                | Obra.artista.ilike(termo)
            )

    if tipo is not None:
        smts = smts.where(Obra.tipo == tipo)

    if genero is not None:
        smts = smts.where(Obra.generos == genero)

    if status is not None:
        smts = smts.where(Obra.status_publicacao == status)

    # Calcula quantas obras pular a cada página
    # Ex: na página 3 vai pular 24 obras e começar na 25
    offset = (limit_works.page - 1) * limit_works.limit
    # Adiciona duas regras no smts
    # offset: diz quantas obras pular
    # limit: pega o limit no schema WorkLimit (12) e limita as obras por página
    smts = smts.offset(offset).limit(limit_works.limit)
    # resultado: Filtra tudo especificado em Obra
    # explorar_obras: Guarda todas as tabelas que atendem aos filtros
    resultado = await session.scalars(select(smts))
    explorar_obras = resultado.all()

    # Retorna uma lista usando obras dentro do schema WorkListResponse
    return WorkListResponse(obras=explorar_obras)


@app.get(
    '/{obra_id}', status_code=HTTPStatus.OK, response_model=WorkDetailResponse
)
async def work_detail(
    session: Session,
    obra_id: uuid.UUID,
):

    obra = await session.scalar(select(Obra).where(Obra.id == obra_id))

    if not obra:
        raise HTTPException(
            detail='Obra não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    return obra


@app.get(
    '/{obra_id}/reviews',
    status_code=HTTPStatus.OK,
    response_model=ListReviewResponse,
)
async def read_reviews(session: Session, obra_id: uuid.UUID):

    resultado = await session.scalars(
        select(Avaliacoes).where(Avaliacoes.obra_id == obra_id)
        )
    avaliacoes = resultado.all()

    return ListReviewResponse(avaliacoes=avaliacoes)


@app.post(
    '/{obra_id}/reviews',
    status_code=HTTPStatus.CREATED,
    response_model=ReviewResponse,
)
async def create_review(
    session: Session,
    usuario: CurrentUser,
    obra_id: uuid.UUID,
    avaliacao: ReviewCreate
):
    obra = await session.scalar(select(Obra).where(Obra.id == obra_id))
    if not obra:
        raise HTTPException(
            detail='Essa não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    nota_avaliacao = Avaliacoes(
        usuario_id=usuario.id,
        obra_id=obra_id,
        nome_usuario=usuario.nome_usuario,
        nota=avaliacao.nota,
        comentario=avaliacao.comentario,
    )

    session.add(nota_avaliacao)
    await session.commit()
    await session.refresh(nota_avaliacao)

    return nota_avaliacao


@app.patch('/reviews/{review_id}', response_model=ReviewResponse)
async def patch_review(
    review_id: uuid.UUID,
    session: Session,
    usuario: CurrentUser,
    review: ReviewUpdate,
):
    db_review = await session.scalar(
        select(Avaliacoes).where(
            Avaliacoes.usuario_id == usuario.id, Avaliacoes.id == review_id)
    )

    if not db_review:
        raise HTTPException(
            detail='Avaliação não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    # põe tudo que tem em 'review' em um dicionário
    # e exclui o que não foi enviado
    for k, v in review.model_dump(exclude_unset=True).items():
        # altera o que tinha em 'review' e troca pelo 'db_review'
        setattr(db_review, k, v)

    session.add(db_review)
    await session.commit()
    await session.refresh(db_review)

    return db_review


@app.delete(
    'review/{review_id}',
    status_code=HTTPStatus.OK,
    response_model=ReviewResponse
)
async def delete_review(
    review_id: uuid.UUID,
    session: Session,
    usuario: CurrentUser
):
    review = session.scalar(
        select(Avaliacoes).where(Avaliacoes.id == review_id)
        )

    if not review:
        raise HTTPException(
            detail='Avaliação não encontrada',
            status_code=HTTPStatus.NOT_FOUND,
        )

    session.delete(review)
    await session.commit()
    await session.refresh(review)

    return {'message': 'Avaliação deletada'}
