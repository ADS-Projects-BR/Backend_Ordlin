from fastapi import FastAPI

from backend_ordlin.routers.auth import app as auth_router
from backend_ordlin.routers.list import app as lists_router
from backend_ordlin.routers.reviews import app as reviews_router
from backend_ordlin.routers.UserFavorite import app as favorite_router
from backend_ordlin.routers.UserLibrary import app as library_router
from backend_ordlin.routers.users import app as users_router
from backend_ordlin.routers.UserTopWork import app as top_work_router
from backend_ordlin.routers.works import app as works_router

app = FastAPI()

app.include_router(auth_router)
app.include_router(lists_router)
app.include_router(reviews_router)
app.include_router(users_router)
app.include_router(works_router)
app.include_router(favorite_router)
app.include_router(library_router)
app.include_router(top_work_router)


@app.get('/', status_code=200)
def read_message():
    return {'message': 'Aplicação no ar'}
