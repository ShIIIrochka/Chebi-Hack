"""Провайдеры для тестирования."""

from contextlib import asynccontextmanager

from src.infra.providers.database import DatabaseProvider


class TestDatabaseProvider:
	"""Тестовый провайдер базы данных с SQLite в памяти."""

	def __init__(self) -> None:
		"""Инициализация тестового провайдера."""
		self._db_provider: DatabaseProvider | None = None
		self._db_uri: str = "sqlite://:memory:"

	async def start(self) -> None:
		"""Подключается к SQLite БД в памяти."""
		self._db_provider = DatabaseProvider(
			db_uri=self._db_uri,
			debug=False,
		)
		await self._db_provider.connect()

	async def stop(self) -> None:
		"""Останавливает подключение к БД."""
		if self._db_provider:
			await self._db_provider.disconnect()

	@property
	def db_provider(self) -> DatabaseProvider:
		"""Возвращает провайдер базы данных."""
		if not self._db_provider:
			raise RuntimeError(
				"Database provider not started. Call start() first."
			)
		return self._db_provider

	@property
	def db_uri(self) -> str:
		"""Возвращает URI базы данных."""
		if not self._db_uri:
			raise RuntimeError("Database not started. Call start() first.")
		return self._db_uri


@asynccontextmanager
async def get_test_database():
	"""Контекстный менеджер для тестовой базы данных.

	Yields:
		TestDatabaseProvider: Провайдер тестовой базы данных
	"""
	provider = TestDatabaseProvider()
	try:
		await provider.start()
		yield provider
	finally:
		await provider.stop()
