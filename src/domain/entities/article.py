from __future__ import annotations

import re

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.domain.entities.base import BaseModel


@dataclass
class Article(BaseModel):
	"""Сущность статьи."""

	title: str
	text: str
	creation_date: datetime
	tags: list[str]
	source: str

	def get_summary(self, max_length: int = 200) -> str:
		"""Генерирует краткое описание статьи (1-2 предложения).

		Args:
			max_length (int): Максимальная длина summary

		Returns:
			str: Краткое описание статьи
		"""
		if not self.text:
			return ""

		text = re.sub(r"<[^>]+>", "", self.text)
		text = re.sub(r"\s+", " ", text).strip()

		if len(text) <= max_length:
			return text

		sentences = re.split(r"[.!?]\s+", text)
		summary = ""
		for sentence in sentences:
			if len(summary + sentence) <= max_length:
				summary += sentence + ". "
			else:
				break

		if not summary:
			summary = text[:max_length].rsplit(" ", 1)[0] + "..."

		return summary.strip()

	@classmethod
	def from_raw(cls, data: dict) -> Article:
		"""Преобразование из словаря в объект Article.

		Args:
			data (dict): Данные для преобразования

		Returns:
			Article: Сущнность статьи
		"""
		return Article(
			id=UUID(data.get("id")),
			title=data.get("title"),
			creation_date=datetime.fromisoformat(data.get("creation_date")),
			tags=data.get("tags"),
			source=data.get("source"),
			text=data.get("text"),
		)
