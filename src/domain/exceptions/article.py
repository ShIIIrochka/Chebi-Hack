from dataclasses import dataclass


@dataclass
class ArticleNotFoundError(Exception):
	"""Ошибка при отсутствии статьи в индексе."""

	message: str | Exception = "Article not found."
