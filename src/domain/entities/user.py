from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import uuid4

from src.domain.entities.base import BaseModel


@dataclass
class User(BaseModel):
	"""Сущность пользователя."""

	email: str
	password: str | None = None
	interests: list[str] = field(default_factory=list)
	created_at: datetime = field(default_factory=datetime.now)
	updated_at: datetime = field(default_factory=datetime.now)

	@classmethod
	def create(
		cls, email: str, password: str | None, interests: list[str]
	) -> User:
		"""Создание пользователя.

		Args:
			email (str): Email пользователя
			password (str | None): Пароль пользователя (опционально для OAuth)
			interests (list[str]): Интересы пользователя

		Returns:
			User: Созданный пользователь.
		"""
		return cls(
			id=uuid4(),
			email=email,
			password=password,
			created_at=datetime.now(),
			updated_at=datetime.now(),
			interests=interests,
		)
