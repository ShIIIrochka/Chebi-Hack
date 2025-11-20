from dataclasses import dataclass


@dataclass
class AccessTokenExpiredError(Exception):
	"""Ошибка при истечении срока жизни access токена."""

	message: str | Exception = "Token expired, need refresh."


@dataclass
class InvalidToken(Exception):
	"""Ошибка при невалидном токене."""

	message: str | Exception = "Token is invalid."
