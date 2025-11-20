import logging

from litestar import Controller, Request, get, post
from litestar.datastructures import State
from litestar.dto import DTOData
from litestar.exceptions import NotAuthorizedException
from litestar.status_codes import HTTP_200_OK, HTTP_204_NO_CONTENT
from punq import Container

from src.api.guards.auth import auth_guard
from src.application.dtos.users import SetInterestsDTO, UserDTO
from src.application.services.user_service import UserService
from src.domain.entities.user import User
from src.domain.exceptions.user import UserNotFoundError


logger = logging.getLogger(__name__)


class UserController(Controller):
	"""Контроллер для работы с пользователями."""

	path = "/users"
	tags = ["Users"]
	guards = [auth_guard]
	security = [{"BearerAuth": []}]

	@get(
		path="/me",
		return_dto=UserDTO,
		status_code=HTTP_200_OK,
		description="Получение информации о текущем пользователе",
	)
	async def get_me(self, request: Request[User, str, State]) -> User:
		"""Получение информации о текущем пользователе."""
		user = request.user if request else None
		if not user:
			raise NotAuthorizedException
		return user

	@get(
		path="/history",
		description="Получение истории поиска пользователя",
		status_code=HTTP_200_OK,
	)
	async def get_user_search_history(
		self, request: Request[User, str, State], container: Container
	) -> list[str]:
		"""Получение истории поиска пользователя."""
		pass

	@post(
		path="/interests/set",
		description="Установка интересов пользователя",
		status_code=HTTP_204_NO_CONTENT,
		dto=SetInterestsDTO,
	)
	async def set_user_interests(
		self,
		request: Request[User, str, State],
		container: Container,
		data: DTOData[User],
	) -> None:
		"""Установка интересов пользователя."""
		user_service: UserService = container.resolve(UserService)
		try:
			await user_service.update_interests(
				user_id=request.user.id,
				interests=data.as_builtins().get("interests"),
			)
		except UserNotFoundError:
			raise NotAuthorizedException
