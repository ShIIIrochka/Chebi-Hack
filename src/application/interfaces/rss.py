from abc import ABC, abstractmethod
from datetime import datetime

from src.domain.entities.article import Article


class IRSSProvider(ABC):
	"""Интерфейс провайдера RSS фидов."""

	@abstractmethod
	async def fetch_articles(self, rss_url: str) -> list[Article]:
		"""Получает статьи из RSS фида.

		Args:
			rss_url (str): URL RSS фида

		Returns:
			list[Article]: Список статей из фида

		Raises:
			ValueError: Если RSS фид невалидный или недоступен
		"""
		raise NotImplementedError

	@abstractmethod
	async def start(self) -> None:
		"""Запускает работу провайдера."""
		raise NotImplementedError

	@abstractmethod
	async def stop(self) -> None:
		"""Останавливает работу провайдера."""
		raise NotImplementedError


class IEntryParser(ABC):
	"""Парсер RSS-элементов."""

	@abstractmethod
	def extract_title(self, entry) -> str:
		"""Извлекает заголовок из RSS-элемента.

		Args:
			entry (dict): RSS-элемент

		Returns:
			str: Заголовок статьи
		"""
		raise NotImplementedError

	@abstractmethod
	def extract_date(self, entry) -> datetime:
		"""Извлекает дату из RSS-элемента.

		Args:
			entry (dict): RSS-элемент

		Returns:
			datetime: Дата публикации статьи
		"""
		raise NotImplementedError

	@abstractmethod
	def extract_text(self, entry) -> str:
		"""Извлекает текст из RSS-элемента.

		Args:
			entry (dict): RSS-элемент

		Returns:
			str: Текст статьи
		"""
		raise NotImplementedError

	@abstractmethod
	def extract_tags(self, entry) -> list[str]:
		"""Извлекает теги из RSS-элемента.

		Args:
			entry (dict): RSS-элемент

		Returns:
			list[str]: Список тегов статьи
		"""
		raise NotImplementedError
