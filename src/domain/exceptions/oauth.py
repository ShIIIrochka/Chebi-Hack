from dataclasses import dataclass


@dataclass
class EmailCouldNotBeFetchedError(Exception):
	"""Исключение при невозможности получить email."""

	message: str | Exception = "Email couldn't be fetched"
