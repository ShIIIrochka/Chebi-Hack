from dataclasses import dataclass


@dataclass
class UserNotFoundError(Exception):
	"""Ошибка при отсутствии пользователя в БД."""

	message: str | Exception = "User not found."


@dataclass
class UserAlreadyExistsError(Exception):
	"""Ошибка при существующем пользователе."""

	message: str | Exception = "User already exists."


@dataclass
class EmailSyntaxError(Exception):
	"""Ошибка при неверном формате email."""

	message: str | Exception = "Wrong email format."
