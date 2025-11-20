from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from src.domain.entities.article import Article
from src.domain.entities.user import User


class IUserRepository(ABC):
	"""Репозиторий для работы с пользователями."""

	@abstractmethod
	async def add(self, user: User) -> User:
		"""Сохраняет пользователя в БД.

		Args:
			user: Доменная сущность пользователя.

		Returns:
			User: Сохраненный пользователь.
		"""
		raise NotImplementedError

	@abstractmethod
	async def get_by_email(self, email: str) -> User | None:
		"""Получает пользователя по email.

		Args:
			email: Email пользователя.

		Returns:
			User | None: Пользователь или None, если не найден.
		"""
		raise NotImplementedError

	@abstractmethod
	async def get_by_id(self, user_id: UUID) -> User | None:
		"""Получает пользователя по ID.

		Args:
			user_id: ID пользователя.

		Returns:
			User | None: Пользователь или None, если не найден.
		"""
		raise NotImplementedError

	@abstractmethod
	async def update_interests(
		self, user_id: UUID, interests: list[str]
	) -> User:
		"""Обновляет интересы пользователя.

		Args:
			user_id: ID пользователя.
			interests: Список интересов (тегов).

		Returns:
			User: Обновленный пользователь.
		"""
		raise NotImplementedError


class IArticleRepository(ABC):
	"""Репозиторий для работы со статьями."""

	@abstractmethod
	async def add(self, article: Article) -> Article:
		"""Индексирует статью в OpenSearch.

		Args:
			article: Доменная сущность статьи.

		Returns:
			Article: Индексированная статья.
		"""
		raise NotImplementedError

	@abstractmethod
	async def get_by_id(self, article_id: UUID) -> Article | None:
		"""Получает статью по ID.

		Args:
			article_id (UUID): ID статьи.

		Returns:
			Article | None: Статья или None, если не найдена.
		"""
		raise NotImplementedError

	@abstractmethod
	async def get_by_link(self, link: str) -> Article | None:
		"""Получает статью по ссылке.

		Args:
			link (str): ID статьи

		Returns:
			Article | None: Статья или None, если не найдена
		"""
		raise NotImplementedError

	@abstractmethod
	async def search(
		self,
		search_text: str | None = None,
		date_from: datetime | None = None,
		date_to: datetime | None = None,
		tags: list[str] | None = None,
		source: str | None = None,
		limit: int = 20,
		offset: int = 0,
	) -> list[Article]:
		"""Поиск статей с фильтрацией.

		Args:
			search_text (str | None): Текст для поиска.
			date_from (datetime | None): Начальная дата фильтрации.
			date_to (datetime | None): Конечная дата фильтрации.
			tags (list[str] | None): Список тегов для фильтрации.
			source (str | None): Фильтр по источнику.
			limit (int): Лимит результатов.
			offset (int): Смещение для пагинации.

		Returns:
			list[Article]: Список найденных статей.
		"""
		raise NotImplementedError

	@abstractmethod
	async def get_popular(
		self,
		limit: int = 20,
		offset: int = 0,
	) -> list[Article]:
		"""Получает наиболее популярные статьи.

		Args:
			limit: Лимит результатов.
			offset: Смещение для пагинации.

		Returns:
			list[Article]: Список популярных статей.
		"""
		raise NotImplementedError

	@abstractmethod
	async def search_by_user_interests(
		self, interests: list[str], limit: int = 20, offset: int = 20
	) -> list[Article]:
		"""Поиск исходя из интересов пользователя.

		Args:
			interests (list[str[): Интересы пользователя
			limit (int): Ограничение на кол-во возвращаемых значений
			offset (int): Смещение для пагинации

		Returns:
			list[Article]: Список из статей
		"""
		raise NotImplementedError

	@abstractmethod
	async def get_existing_sources(self, sources: list[str]) -> set[str]:
		"""Получает множество существующих источников.

		Args:
			sources (list[str]): Список URL для проверки

		Returns:
			set[str]: Множество существующих источников
		"""
		raise NotImplementedError
