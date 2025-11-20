from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from tortoise import Tortoise
from tortoise.transactions import in_transaction


class IDatabaseProvider(ABC):
	"""Интерфейс провайдера базы данных."""

	@abstractmethod
	async def connect(self) -> None:
		"""Подключение к базе данных."""
		raise NotImplementedError

	@abstractmethod
	async def disconnect(self) -> None:
		"""Отключение от базы данных."""
		raise NotImplementedError

	@abstractmethod
	@asynccontextmanager
	async def provide_transaction(self) -> AsyncGenerator:
		"""Предоставляет транзакцию для работы с БД."""
		raise NotImplementedError


class DatabaseProvider(IDatabaseProvider):
	"""Провайдер базы данных."""

	def __init__(self, db_uri: str, debug: bool = False) -> None:
		"""Конструктор.

		Args:
			db_uri (str): URI базы данных.
			debug (bool): Режим отладки.
		"""
		super().__init__()
		self._db_uri = db_uri
		self._debug = debug
		self._modules = {
			"models": ["src.infra.models"],
		}

	async def connect(self) -> None:
		"""Подключение к базе данных."""
		await Tortoise.init(
			db_url=self._db_uri,
			modules=self._modules,
		)
		await Tortoise.generate_schemas()

	async def disconnect(self) -> None:
		"""Отключение от базы данных."""
		await Tortoise.close_connections()

	@asynccontextmanager
	async def provide_transaction(self) -> AsyncGenerator:
		"""Предоставляет транзакцию для работы с БД.

		Yields:
			Транзакция Tortoise.
		"""
		async with in_transaction() as transaction:
			yield transaction
