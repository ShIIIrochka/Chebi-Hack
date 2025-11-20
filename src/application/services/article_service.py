import logging

from datetime import datetime, timedelta
from uuid import UUID

from src.application.interfaces.repositories import (
	IArticleRepository,
)
from src.domain.entities.article import Article
from src.domain.entities.user import User
from src.domain.exceptions.article import ArticleNotFoundError


logger = logging.getLogger(__name__)


class ArticleService:
	"""Сервис для работы со статьями."""

	def __init__(
		self,
		repository: IArticleRepository,
	) -> None:
		"""Конструктор.

		Args:
			repository (IArticleRepository): Репозиторий статей
		"""
		self._repo = repository

	async def index_from_rss(self, articles: list[Article]) -> list[Article]:
		"""Индексирует статьи из RSS фида.

		Если статья с таким source уже существует, она будет обновлена новой версией.
		Если в списке есть несколько статей с одной ссылкой, последняя заменит предыдущие.

		Returns:
			list[Article]: Список проиндексированных статей
		"""
		if not articles:
			return []

		indexed_articles = []

		articles_by_source = {}
		for article in articles:
			if article.source:
				articles_by_source[article.source] = article

		for article in articles_by_source.values():
			try:
				indexed_article = await self._repo.add(article)
				indexed_articles.append(indexed_article)
			except Exception as e:
				logger.error(
					f"Failed to index article {article.source}: {e}",
					exc_info=True,
				)

		return indexed_articles

	async def get_article(self, article_id: UUID) -> Article:
		"""Получает статью по ID.

		Args:
			article_id (UUID): ID статьи

		Returns:
			Article: Статья

		Raises:
			ArticleNotFoundError: Если статья не найдена
		"""
		try:
			article = await self._repo.get_by_id(article_id)
		except ValueError:
			raise ArticleNotFoundError
		if not article:
			raise ArticleNotFoundError

		if hasattr(self._repo, "increment_views"):
			await self._repo.increment_views(article_id)

		return article

	def _parse_date_filter(
		self, date_str: str
	) -> tuple[datetime | None, datetime | None]:
		"""Парсит строку даты в диапазон дат.

		Args:
			date_str: Строка даты (y, m, t)

		Returns:
			tuple[datetime | None, datetime | None]: Начальная и конечная даты
		"""
		now = datetime.now()

		if date_str == "t":
			start = now - timedelta(1)
			return start, now
		elif date_str == "m":
			start = now - timedelta(30)
			return start, now
		elif date_str == "y":
			start = now - timedelta(365)
			return start, now

		return None, None

	async def search_articles(
		self,
		search_text: str | None,
		date: str | None,
		tags: list[str] | None,
		source: str | None = None,
		limit: int = 100,
		offset: int = 0,
	) -> list[Article]:
		"""Поиск статей с фильтрацией.

		Args:
			search_text (str | None): Текст для поиска
			date (str | None): Дата в формате y (год), m (месяц), t (сегодня)
			tags (list[str] | None): Список тегов для фильтрации
			source (str | None): Фильтр по источнику (например, "habr", "dev.to")
			limit (int): Лимит результатов
			offset (int): Смещение для пагинации

		Returns:
			list[Article]: Список найденных статей
		"""
		date_from, date_to = None, None

		if date:
			date_from, date_to = self._parse_date_filter(date)

		return await self._repo.search(
			search_text=search_text,
			date_from=date_from,
			date_to=date_to,
			tags=tags,
			source=source,
			limit=limit,
			offset=offset,
		)

	async def get_popular_articles(
		self,
		limit: int = 100,
		offset: int = 0,
	) -> list[Article]:
		"""Получает наиболее популярные статьи.

		Args:
			limit (int): Лимит результатов
			offset (int): Смещение для пагинации

		Returns:
			list[Article]: Список популярных статей
		"""
		return await self._repo.get_popular(limit=limit, offset=offset)

	async def get_articles_feed(
		self,
		user: User | None = None,
		limit: int = 100,
		offset: int = 0,
	) -> list[Article]:
		"""Получает ленту статей с учетом предпочтений пользователя.

		Args:
			user (User): Пользователь
			limit (int): Лимит результатов
			offset (int): Смещение для пагинации

		Returns:
			list[Article]: Список статей
		"""
		return await self._repo.search_by_user_interests(
			interests=user.interests, limit=limit, offset=offset
		)

	async def summarize_article(self, article_id: UUID) -> str:
		"""Генерирует AI сводку по статье.

		Args:
			article_id: ID статьи.

		Returns:
			str: Сводка статьи.

		Raises:
			ArticleNotFoundError: Если статья не найдена.
		"""
		article = await self.get_article(article_id)

		# Заглушка для AI сводки
		summary = article.text[:200]
		if len(article.text) > 200:
			summary += "..."

		return summary
