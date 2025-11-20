import logging

from typing import Any

from litestar import Request, Response
from litestar.exceptions import HTTPException
from litestar.status_codes import HTTP_500_INTERNAL_SERVER_ERROR


logger = logging.getLogger(__name__)


def create_exception_handlers() -> dict[type[Exception], Any]:
	"""Создает обработчики исключений для приложения."""
	return {
		Exception: generic_exception_handler,
		HTTPException: http_exception_handler,
	}


def generic_exception_handler(request: Request, exc: Exception) -> Response:
	"""Обработчик для всех необработанных исключений."""
	logger.error(
		f"Unhandled exception: {type(exc).__name__}: {exc}",
		exc_info=exc,
		extra={
			"path": request.url.path,
			"method": request.method,
			"client": request.client.host if request.client else None,
		},
	)
	return Response(
		content={"detail": "Internal server error"},
		status_code=HTTP_500_INTERNAL_SERVER_ERROR,
	)


def http_exception_handler(request: Request, exc: HTTPException) -> Response:
	"""Обработчик для HTTP исключений."""
	logger.warning(
		f"HTTP exception: {exc.status_code} - {exc.detail}",
		extra={
			"path": request.url.path,
			"method": request.method,
			"status_code": exc.status_code,
			"client": request.client.host if request.client else None,
		},
	)
	return Response(
		content={"detail": exc.detail},
		status_code=exc.status_code,
	)
