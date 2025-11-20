"""Контейнеры для тестирования."""

from uuid import UUID

from punq import Container

from src.application.interfaces.repositories import IUserRepository
from src.application.services.user_service import UserService
from src.infra.providers.database import DatabaseProvider
from src.infra.repositories.user import UserRepository
from tests.testproviders import TestDatabaseProvider


def build_integration_test_container(
	test_db_provider: TestDatabaseProvider,
) -> Container:
	"""Сборщик тестового интеграционного контейнера.

	Args:
		test_db_provider: Провайдер тестовой базы данных

	Returns:
		Container: Контейнер с зависимостями для интеграционных тестов
	"""
	container = Container()

	# Регистрируем провайдер базы данных из тестового контейнера
	container.register(
		DatabaseProvider,
		instance=test_db_provider.db_provider,
	)

	# Регистрируем репозиторий пользователей
	container.register(
		IUserRepository,
		factory=lambda: UserRepository(),
	)

	# Регистрируем сервис пользователей
	container.register(
		UserService,
		factory=lambda: UserService(
			repository=container.resolve(IUserRepository),
		),
	)

	return container


class MockUserRepository:
	"""Мок репозитория пользователей для юнит тестов."""

	def __init__(self) -> None:
		"""Инициализация мок репозитория."""
		self._users: dict[str, dict] = {}
		self._users_by_id: dict[str, dict] = {}

	async def add(self, user) -> object:
		"""Добавляет пользователя в мок хранилище.

		Args:
			user: Пользователь для добавления

		Returns:
			Пользователь
		"""
		user_dict = {
			"id": user.id,
			"email": user.email,
			"password": user.password,
			"interests": user.interests,
			"created_at": user.created_at,
			"updated_at": user.updated_at,
		}
		if user.email in self._users:
			raise ValueError("User already exists")
		self._users[user.email] = user_dict
		self._users_by_id[str(user.id)] = user_dict
		return user

	async def get_by_email(self, email: str) -> object | None:
		"""Получает пользователя по email.

		Args:
			email: Email пользователя

		Returns:
			Пользователь или None
		"""
		user_dict = self._users.get(email)
		if not user_dict:
			return None

		from src.domain.entities.user import User

		user_id = user_dict["id"]
		if isinstance(user_id, str):
			user_id = UUID(user_id)

		return User(
			id=user_id,
			email=user_dict["email"],
			password=user_dict["password"],
			interests=user_dict["interests"],
			created_at=user_dict["created_at"],
			updated_at=user_dict["updated_at"],
		)

	async def get_by_id(self, user_id) -> object | None:
		"""Получает пользователя по ID.

		Args:
			user_id: ID пользователя

		Returns:
			Пользователь или None
		"""
		user_dict = self._users_by_id.get(str(user_id))
		if not user_dict:
			return None

		from src.domain.entities.user import User

		user_id = user_dict["id"]
		if isinstance(user_id, str):
			user_id = UUID(user_id)

		return User(
			id=user_id,
			email=user_dict["email"],
			password=user_dict["password"],
			interests=user_dict["interests"],
			created_at=user_dict["created_at"],
			updated_at=user_dict["updated_at"],
		)

	async def update_interests(self, user_id, interests: list[str]) -> object:
		"""Обновляет интересы пользователя.

		Args:
			user_id: ID пользователя
			interests: Список интересов

		Returns:
			Обновленный пользователь
		"""
		user_dict = self._users_by_id.get(str(user_id))
		if not user_dict:
			raise ValueError(f"User with id {user_id} not found")

		user_dict["interests"] = interests

		from src.domain.entities.user import User

		user_id = user_dict["id"]
		if isinstance(user_id, str):
			user_id = UUID(user_id)

		return User(
			id=user_id,
			email=user_dict["email"],
			password=user_dict["password"],
			interests=user_dict["interests"],
			created_at=user_dict["created_at"],
			updated_at=user_dict["updated_at"],
		)


def build_unit_test_container() -> Container:
	"""Сборщик контейнера для юнит тестов.

	Returns:
		Container: Контейнер с зависимостями для юнит тестов
	"""
	container = Container()

	# Регистрируем мок репозитория
	container.register(
		IUserRepository,
		factory=lambda: MockUserRepository(),
	)

	# Регистрируем сервис пользователей
	container.register(
		UserService,
		factory=lambda: UserService(
			repository=container.resolve(IUserRepository),
		),
	)

	return container
