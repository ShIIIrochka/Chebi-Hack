from src.application.interfaces.oauth import IOAuthProvider
from src.domain.exceptions.oauth import EmailCouldNotBeFetchedError


class OAuthService:
	"""Сервис для oauth."""

	def __init__(self, oauth_provider: IOAuthProvider) -> None:
		"""Конструктор.

		oauth_provider (IOAuthProvider): Провайдер для oauth
		"""
		self.oauth_provider: IOAuthProvider = oauth_provider

	async def fetch_user_email(self, code: str) -> str:
		"""Получение email-а из yandex аккаунта пользователя.

		Args:
			code (str): Код для получения информации о пользователе

		Returns:
			str: Email пользователя
		"""
		user_info = await self.oauth_provider.fetch_user_info(code)
		email = user_info.get("default_email")

		if not email:
			raise EmailCouldNotBeFetchedError
		return email

	async def get_auth_url(self) -> str:
		"""Получение авторизационной ссылки.

		Returns:
			str: Ссылка
		"""
		return await self.oauth_provider.get_authorization_url()
