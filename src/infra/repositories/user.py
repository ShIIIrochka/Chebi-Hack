import logging

from dataclasses import asdict
from uuid import UUID

from tortoise.exceptions import IntegrityError
from tortoise.transactions import in_transaction

from src.application.interfaces.repositories import IUserRepository
from src.domain.entities.user import User
from src.infra.models.user import User as UserModel


logger = logging.getLogger(__name__)


class UserRepository(IUserRepository):
	"""Репозиторий для работы с пользователями."""

	def __init__(self) -> None:
		"""Конструктор."""
		super().__init__()

	async def add(self, user: User) -> User:
		"""Сохраняет пользователя в БД.

		Args:
			user: Доменная сущность пользователя.

		Returns:
			User: Сохраненный пользователь.
		"""
		async with in_transaction():
			try:
				user_model = await UserModel.create(**asdict(user))
			except IntegrityError:
				raise ValueError
		return user_model.to_entity()

	async def get_by_email(self, email: str) -> User | None:
		"""Получает пользователя по email.

		Args:
			email: Email пользователя.

		Returns:
			Optional[User]: Пользователь или None, если не найден.
		"""
		user_model = await UserModel.filter(email=email).first()
		if not user_model:
			return None
		return user_model.to_entity()

	async def get_by_id(self, user_id: UUID) -> User | None:
		"""Получает пользователя по ID.

		Args:
			user_id: ID пользователя.

		Returns:
			User | None: Пользователь или None, если не найден.
		"""
		user_model = await UserModel.filter(id=user_id).first()
		if not user_model:
			return None
		return user_model.to_entity()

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
		async with in_transaction():
			user_model = await UserModel.filter(id=user_id).first()
			if not user_model:
				raise ValueError(f"User with id {user_id} not found")
			user_model.interests = interests
			await user_model.save()
		return user_model.to_entity()
