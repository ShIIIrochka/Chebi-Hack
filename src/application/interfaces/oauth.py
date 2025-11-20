from abc import ABC, abstractmethod
from typing import Any


class IOAuthProvider(ABC):
	"""Интерфейс провайдера OAuth."""

	@abstractmethod
	async def fetch_user_info(self, code: str) -> dict[str, Any]:
		"""Получение информации о пользователе.

		Args:
			code (str): Код авторизации.

		Returns:
			dict[str, Any]: Информация о пользователе.
		"""
		raise NotImplementedError

	@abstractmethod
	async def get_authorization_url(self) -> str:
		"""Получение авторизационнной ссылки.

		Returns:
			str: Авторизационная ссылка
		"""
		raise NotImplementedError
