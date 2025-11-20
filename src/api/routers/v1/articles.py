from typing import Literal
from uuid import UUID

from litestar import Controller, Request, get, post
from litestar.datastructures import State
from litestar.dto import DataclassDTO
from litestar.exceptions import (
	HTTPException,
	NotAuthorizedException,
	NotFoundException,
)
from litestar.status_codes import (
	HTTP_200_OK,
)
from punq import Container

from src.api.guards.auth import auth_guard
from src.application.dtos.articles import (
	ArticleDTO,
	ArticlePreview,
	ArticlePreviewDTO,
)
from src.application.services.article_service import ArticleService
from src.application.services.summarize_service import SummarizeService
from src.domain.entities.article import Article
from src.domain.entities.user import User
from src.domain.exceptions.article import ArticleNotFoundError


class ArticleController(Controller):
	"""Контроллер для статей."""

	path = "/articles"
	tags = ["Articles"]
	guards = [auth_guard]
	security = [{"BearerAuth": []}]

	@get(
		path="/{id:uuid}",
		description="Получение карточки новости по id",
		status_code=HTTP_200_OK,
		return_dto=ArticleDTO,
	)
	async def get_article(self, id: UUID, container: Container) -> Article:
		"""Получение карточки новости по id."""
		article_service: ArticleService = container.resolve(ArticleService)
		try:
			return await article_service.get_article(id)
		except ArticleNotFoundError:
			raise NotFoundException(detail="Article not found.")

	@post(
		path="/{id:uuid}/summarize",
		description="Получение ИИ сводки по конкретной статье",
		status_code=HTTP_200_OK,
	)
	async def summarize_article(self, id: UUID, container: Container) -> str:
		"""Получает статью из базы данных по ID и генерирует для нее сводку."""
		try:
			article_service: ArticleService = container.resolve(ArticleService)
			article: Article = await article_service.get_article(id)
			if not article:
				raise NotFoundException(detail="Article not found.")

			text = article.text
			summarize_service: SummarizeService = container.resolve(
				SummarizeService
			)
			result = await summarize_service.summarize_article(text)

			return result

		except HTTPException:
			raise
		except Exception as e:
			print(f"4 - Общая ошибка: {e}")
			raise HTTPException(
				status_code=500,
				detail="Ошибка при получении сводки для статьи",
			)

	@get(
		path="",
		description="Получение ленты из статей",
		status_code=HTTP_200_OK,
		return_dto=ArticlePreviewDTO,
	)
	async def get_articles(
		self,
		container: Container,
		request: Request[User | None, str, State] | None = None,
		limit: int = 100,
		offset: int = 0,
	) -> list[ArticlePreview]:
		"""Получение ленты из статей."""
		article_service: ArticleService = container.resolve(ArticleService)
		user = request.user if request else None
		if not user:
			raise NotAuthorizedException
		articles = await article_service.get_articles_feed(
			user=user, limit=limit, offset=offset
		)
		return [ArticlePreview.from_article(article) for article in articles]

	@get(
		path="/search",
		description="Поиск статьи с фильтрацией по дате, тегам и источнику",
		status_code=HTTP_200_OK,
		return_dto=DataclassDTO[ArticlePreviewDTO],
	)
	async def search_articles(
		self,
		container: Container,
		search_text: str | None = None,
		date: Literal["y", "t", "m"] | None = None,
		tags: list[str] | None = None,
		source: str | None = None,
		limit: int = 100,
		offset: int = 0,
	) -> list[ArticlePreview]:
		"""Поиск статьи с фильтрацией по дате, тегам и источнику.

		Args:
			search_text: Текст для поиска
			date: Фильтр по дате - "y" (год), "m" (месяц), "t" (сегодня)
			tags: Список тегов для фильтрации
			source: Фильтр по источнику (например, "habr", "dev.to")
			limit: Лимит результатов
			offset: Смещение для пагинации
			container: DI контейнер
		"""
		article_service: ArticleService = container.resolve(ArticleService)
		articles = await article_service.search_articles(
			search_text=search_text,
			date=date,
			tags=tags,
			source=source,
			limit=limit,
			offset=offset,
		)
		return [ArticlePreview.from_article(article) for article in articles]
