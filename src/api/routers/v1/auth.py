import logging

from litestar import Controller, Request, Response, get, post
from litestar.datastructures import Cookie, State
from litestar.dto import DTOData
from litestar.exceptions import (
	ClientException,
	NotAuthorizedException,
	NotFoundException,
	ServiceUnavailableException,
	ValidationException,
)
from litestar.status_codes import HTTP_200_OK
from punq import Container

from src.application.dtos.tokens import JWTTokens
from src.application.dtos.users import CreateUserDTO, LoginUserDTO
from src.application.services.auth_service import AuthService
from src.application.services.oauth_service import OAuthService
from src.application.services.user_service import UserService
from src.domain.entities.user import User
from src.domain.exceptions.oauth import EmailCouldNotBeFetchedError
from src.domain.exceptions.user import (
	EmailSyntaxError,
	UserAlreadyExistsError,
	UserNotFoundError,
)
from src.domain.value_objects.tokens import JWT


logger = logging.getLogger(__name__)


class AuthController(Controller):
	"""Контроллер для работы с авторизацией."""

	path = "/auth"
	tags = ["auth"]

	@get(
		path="/yandex/auth-url", description="Получение авторизационной ссылки"
	)
	async def get_auth_url(self, container: Container) -> str:
		"""Получение авторизационной ссылки."""
		oauth_service: OAuthService = container.resolve(OAuthService)
		return await oauth_service.get_auth_url()

	@post(
		path="/yandex/authorize",
		description="Авторизация пользователя через OAuth",
		return_dto=JWTTokens,
	)
	async def oauth_authorize(
		self, container: Container, code: str
	) -> Response[JWT]:
		"""Авторизация через OAuth провайдер (Яндекс)."""
		user_service: UserService = container.resolve(UserService)
		auth_service: AuthService = container.resolve(AuthService)
		oauth_service: OAuthService = container.resolve(OAuthService)

		logger.info("Fetching user info from OAuth provider")
		try:
			email = await oauth_service.fetch_user_email(code)
		except EmailCouldNotBeFetchedError as exc:
			logger.exception("OAuth provider didn't return user email")
			raise ServiceUnavailableException from exc

		try:
			user = await user_service.get_by_email(email)
		except UserNotFoundError:
			logger.info("User with email %s not found, creating new", email)
			user = await user_service.create(User(email=email))
		tokens = await auth_service.auth_user(user)
		return Response(
			tokens,
			cookies=[
				Cookie(
					key="token",
					value=tokens.refresh,
					httponly=True,
					samesite="strict",
					domain=container.resolve("config").app_domain,
					max_age=container.resolve("config").refresh_exp,
				),
			],
			headers={"Authorization": f"Bearer {tokens.access}"},
		)

	@post(
		path="/register",
		description="Базовая регистрация",
		dto=CreateUserDTO,
		return_dto=JWTTokens,
	)
	async def register(
		self,
		data: User,
		container: Container,
	) -> Response[JWT]:
		"""Регистрация пользователя."""
		user_service: UserService = container.resolve(UserService)
		auth_service: AuthService = container.resolve(AuthService)
		try:
			user = await user_service.create(data)
		except EmailSyntaxError:
			raise ValidationException(detail="Invalid email format.")
		except UserAlreadyExistsError:
			raise ClientException(detail="Email already taken")
		tokens = await auth_service.auth_user(user)
		return Response(
			tokens,
			cookies=[
				Cookie(
					key="token",
					value=tokens.refresh,
					httponly=True,
					samesite="strict",
					max_age=container.resolve("config").refresh_exp,
				),
			],
			headers={"Authorization": f"Bearer {tokens.access}"},
		)

	@post(
		path="/refresh",
		status_code=HTTP_200_OK,
		return_dto=JWTTokens,
		description="Обновление access токена пользователя",
	)
	async def refresh(
		self,
		request: Request[User, str, State],
		container: Container,
	) -> Response[JWT]:
		"""Обновление токенов."""
		auth_service: AuthService = container.resolve(AuthService)
		token: str | None = request.cookies.get("token")
		if token:
			tokens = await auth_service.refresh_tokens(token)
		else:
			raise NotAuthorizedException
		return Response(
			tokens,
			cookies=[
				Cookie(
					key="token",
					value=tokens.refresh,
					httponly=True,
					samesite="strict",
					domain=container.resolve("config").app_domain,
					max_age=container.resolve("config").refresh_exp,
				),
			],
			headers={"Authorization": f"Bearer {tokens.access}"},
		)

	@post(
		path="/login",
		description="Вход в аккаунт",
		status_code=HTTP_200_OK,
		dto=LoginUserDTO,
		return_dto=JWTTokens,
	)
	async def login(
		self,
		data: DTOData[User],
		container: Container,
	) -> Response[JWT]:
		"""Вход пользователя."""
		user_service: UserService = container.resolve(UserService)
		auth_service: AuthService = container.resolve(AuthService)
		try:
			user = await user_service.get_by_email(
				data.as_builtins().get("email")
			)
		except UserNotFoundError as e:
			raise NotFoundException(detail=str(e))
		except EmailSyntaxError as e:
			raise ValidationException(detail=str(e))
		tokens = await auth_service.auth_user(user)
		return Response(
			tokens,
			cookies=[
				Cookie(
					key="token",
					value=tokens.refresh,
					httponly=True,
					samesite="strict",
					domain=container.resolve("config").app_domain,
					max_age=container.resolve("config").refresh_exp,
				),
			],
			headers={"Authorization": f"Bearer {tokens.access}"},
		)
