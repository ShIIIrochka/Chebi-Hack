import logging

from contextlib import asynccontextmanager

from litestar import Litestar
from litestar.config.cors import CORSConfig
from litestar.openapi import OpenAPIConfig
from litestar.openapi.spec import Components, SecurityScheme

from src.api.middlewares import middlewares
from src.api.routers.v1 import v1_router
from src.api.routers.v1.error_handling import create_exception_handlers
from src.application.interfaces.rss import IRSSProvider
from src.infra.config.container import build_container
from src.infra.config.logging import setup_logging
from src.infra.providers.database import DatabaseProvider, IDatabaseProvider
from src.infra.providers.opensearch import OpensearchProvider


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: Litestar):
	"""Лайфспан."""
	database_provider: DatabaseProvider = app.state.container.resolve(
		IDatabaseProvider
	)
	await database_provider.connect()

	opensearch_provider: OpensearchProvider = app.state.container.resolve(
		OpensearchProvider
	)
	await opensearch_provider.ensure_index()

	rss_indexer = app.state.container.resolve(IRSSProvider)
	await rss_indexer.start()

	try:
		yield
	finally:
		await rss_indexer.stop()
		await database_provider.disconnect()


def create_app() -> Litestar:
	"""Создание приложения."""
	setup_logging()
	container = build_container()
	openapi_config = OpenAPIConfig(
		title="T-Новости",
		version="1.0.0",
		components=Components(
			security_schemes={
				"BearerAuth": SecurityScheme(
					type="http",
					scheme="bearer",
					bearer_format="JWT",
				)
			}
		),
	)

	litestar_app = Litestar(
		route_handlers=[v1_router],
		openapi_config=openapi_config,
		lifespan=[lifespan],
		middleware=middlewares,
		dependencies={"container": lambda: container},
		exception_handlers=create_exception_handlers(),
	)
	litestar_app.state.container = container
	cors_config = CORSConfig(
		allow_origins=[
			"*"
		],
	)
	litestar_app.cors_config = cors_config
	return litestar_app


app = create_app()


if __name__ == "__main__":
	import uvicorn

	uvicorn.run(app)
