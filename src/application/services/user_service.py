from uuid import UUID

from email_validator import validate_email

from src.application.interfaces.repositories import IUserRepository
from src.domain.entities.user import User
from src.domain.exceptions.user import (
	EmailSyntaxError,
	UserAlreadyExistsError,
	UserNotFoundError,
)


class UserService:
	"""Сервис для работы с пользователями."""

	def __init__(self, repository: IUserRepository) -> None:
		"""Конструктор.

		Args:
			repository: Репозиторий пользователей
		"""
		self._repo = repository

	async def create(self, user: User) -> User:
		"""Сохраняет пользователя в БД.

		Args:
			user (User): Пользователь

		Returns:
			User: Сохраненный пользователь
		"""
		self._validate_email(user.email)
		user = User.create(
			email=user.email, password=user.password, interests=user.interests
		)
		try:
			saved_user = await self._repo.add(user)
		except ValueError:
			raise UserAlreadyExistsError
		return saved_user

	async def get_by_email(self, email: str) -> User:
		"""Получает пользователя по email.

		Args:
			email: Email пользователя

		Returns:
			User: Пользователь

		Raises:
			UserNotFoundError: Если пользователь не найден
		"""
		user = await self._repo.get_by_email(email)

		if not user:
			raise UserNotFoundError
		return user

	async def get_by_id(self, id: UUID) -> User:
		"""Получает пользователя по ID.

		Args:
			id (UUID): ID пользователя

		Returns:
			User: Пользователь

		Raises:
			UserNotFoundError: Если пользователь не найден
		"""
		user = await self._repo.get_by_id(id)
		if not user:
			raise UserNotFoundError
		return user

	async def update_interests(
		self, user_id: UUID, interests: list[str]
	) -> User:
		"""Обновляет интересы пользователя.

		Args:
			user_id: ID пользователя.
			interests: Список интересов (тегов).

		Returns:
			User: Обновленный пользователь.

		Raises:
			UserNotFoundError: Если пользователь не найден.
		"""
		user = await self._repo.get_by_id(user_id)
		if not user:
			raise UserNotFoundError

		return await self._repo.update_interests(user_id, interests)

	@staticmethod
	def _validate_email(email: str) -> None:
		"""Валидация email.

		Args:
			email (str): Email для валидации
		"""
		try:
			validate_email(email, strict=False)
		except Exception:
			raise EmailSyntaxError
