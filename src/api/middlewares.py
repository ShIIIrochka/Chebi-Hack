from uuid import UUID

from litestar.connection import ASGIConnection
from litestar.middleware import (
	AbstractAuthenticationMiddleware,
	AuthenticationResult,
	DefineMiddleware,
)

from src.application.services.auth_service import AuthService
from src.application.services.user_service import UserService


class AuthMiddleware(AbstractAuthenticationMiddleware):
	"""Мидлвеер для авторизации пользователя."""

	async def authenticate_request(
		self, connection: ASGIConnection
	) -> AuthenticationResult:
		"""Авторизуем через реквест."""
		container = connection.app.state.container
		auth_service: AuthService = container.resolve(AuthService)
		user_service: UserService = container.resolve(UserService)

		auth_header = connection.headers.get("Authorization")
		if auth_header:
			if auth_header.startswith("Bearer "):
				token = auth_header.split("Bearer ")[-1]
			else:
				token = auth_header
			try:
				payload = await auth_service.get_payload(token)
				user = await user_service.get_by_id(UUID(payload.user_id))
				return AuthenticationResult(user=user, auth=token)
			except Exception:
				return AuthenticationResult(user=None, auth=None)
		else:
			return AuthenticationResult(user=None, auth=None)


auth_mw = DefineMiddleware(AuthMiddleware, exclude="schema")
middlewares = [auth_mw]
