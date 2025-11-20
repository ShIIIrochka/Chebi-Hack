import logging

from typing import Any

from httpx import AsyncClient
from jam.aio import Jam

from src.application.interfaces.oauth import IOAuthProvider


logger = logging.getLogger(__name__)


class YandexOAuthProvider(IOAuthProvider):
	"""Провайдер OAuth."""

	def __init__(self, jam: Jam) -> None:
		"""Конструктор.

		Args:
			jam (Jam): Объект Jam.
		"""
		self.jam = jam
		self.provider_name = "yandex"

	async def fetch_user_info(self, code: str) -> dict[str, Any]:
		"""Получение информации о пользователе.

		Args:
			code (str): Код авторизации.

		Returns:
			dict[str, Any]: Информация о пользователе.
		"""
		tokens = await self.jam.oauth2_fetch_token(
			provider=self.provider_name,
			code=code,
		)
		logger.debug(f"Tokens fetched {tokens}")
		return await self._fetch_user_info(tokens["access_token"])

	async def get_authorization_url(self) -> str:
		"""Получение авторизационной ссылки.

		Returns:
			str: Ссылка
		"""
		return await self.jam.oauth2_get_authorized_url(
			provider=self.provider_name, scope=["login:email"]
		)

	async def _fetch_user_info(self, oauth_token: str) -> dict[str, Any]:
		async with AsyncClient() as client:
			logger.debug("Requesting user info from yandex...")
			response = await client.get(
				"https://login.yandex.ru/info",
				params={"format": "json", "oauth_token": oauth_token},
			)
			response.raise_for_status()
			user_info = response.json()
			logger.debug(f"Received user info {user_info}")
			return user_info
