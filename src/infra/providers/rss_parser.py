from datetime import datetime
from email.utils import parsedate_to_datetime

from src.application.interfaces.rss import IEntryParser


class EntryParser(IEntryParser):
	"""Парсер RSS-элементов."""

	def _get_attr(self, entry, key: str, default=None):
		"""Безопасное получение атрибута из entry (может быть dict или объект)."""
		if hasattr(entry, key):
			return getattr(entry, key, default)
		if isinstance(entry, dict):
			return entry.get(key, default)
		return default

	def extract_title(self, entry) -> str:
		"""Извлекает заголовок из RSS-элемента."""
		title = self._get_attr(entry, "title", "Untitled")
		return str(title) if title else "Untitled"

	def extract_date(self, entry) -> datetime:
		"""Извлекает дату из RSS-элемента."""
		# Сначала пробуем распарсенные даты (feedparser уже распарсил)
		for key in ("published_parsed", "updated_parsed"):
			val = self._get_attr(entry, key)
			if val:
				try:
					return datetime(*val[:6])
				except (TypeError, ValueError):
					continue

		# Если распарсенных дат нет, пробуем строковые даты
		for key in ("published", "updated", "pubDate"):
			date_str = self._get_attr(entry, key)
			if date_str:
				try:
					# Пробуем распарсить через email.utils (стандартная библиотека)
					parsed_dt = parsedate_to_datetime(str(date_str))
					if parsed_dt:
						return parsed_dt.replace(tzinfo=None)
				except (TypeError, ValueError, AttributeError):
					continue

		return datetime.now()

	def extract_text(self, entry) -> str:
		"""Извлекает текст из RSS-элемента."""
		# Пробуем получить content
		content = self._get_attr(entry, "content")
		if content:
			try:
				if isinstance(content, list) and len(content) > 0:
					first_content = content[0]
					if hasattr(first_content, "value"):
						text = str(first_content.value)
					else:
						text = str(first_content)
					if text and text.strip():
						return text
				elif content:
					text = str(content)
					if text and text.strip():
						return text
			except Exception:
				pass

		# Пробуем summary
		summary = self._get_attr(entry, "summary")
		if summary:
			try:
				text = str(summary)
				if text and text.strip():
					return text
			except Exception:
				pass

		# Пробуем description
		description = self._get_attr(entry, "description")
		if description:
			try:
				text = str(description)
				if text and text.strip():
					return text
			except Exception:
				pass

		return ""

	def extract_tags(self, entry) -> list[str]:
		"""Извлекает теги из RSS-элемента."""
		tags = []

		# Пробуем получить tags
		entry_tags = self._get_attr(entry, "tags")
		if entry_tags and isinstance(entry_tags, list):
			for tag in entry_tags:
				if hasattr(tag, "term"):
					tags.append(str(tag.term))
				else:
					tags.append(str(tag))

		# Если тегов нет, пробуем category
		if not tags:
			category = self._get_attr(entry, "category")
			if category:
				if isinstance(category, list):
					tags = [str(c) for c in category]
				else:
					tags = [str(category)]

		return [t.strip().lower() for t in tags if t.strip()]
