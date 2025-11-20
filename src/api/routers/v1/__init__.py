from litestar import Router

from src.api.routers.v1.articles import ArticleController
from src.api.routers.v1.auth import AuthController
from src.api.routers.v1.users import UserController

v1_router = Router(path="/v1", route_handlers=[AuthController, UserController, ArticleController])
