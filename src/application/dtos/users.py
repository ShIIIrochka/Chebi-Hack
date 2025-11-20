from litestar.dto import DTOConfig, DataclassDTO

from src.domain.entities.user import User


class UserDTO(DataclassDTO[User]):
	"""DTO для пользователя."""

	config = DTOConfig(exclude={"password"})


class CreateUserDTO(DataclassDTO[User]):
	"""DTO для создания пользователя."""

	config = DTOConfig(exclude={"updated_at", "created_at", "id"})


class LoginUserDTO(DataclassDTO[User]):
	"""DTO для логина пользователя."""

	config = DTOConfig(include={"email", "password"})


class SetInterestsDTO(DataclassDTO[User]):
	"""DTO для установки интересов пользователя."""

	config = DTOConfig(include={"interests"})
