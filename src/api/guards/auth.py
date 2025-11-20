# -*- coding: utf-8 -*-

import logging

from litestar.connection import ASGIConnection
from litestar.exceptions import NotAuthorizedException
from litestar.handlers import BaseRouteHandler


logger = logging.getLogger(__name__)


async def auth_guard(connection: ASGIConnection, _: BaseRouteHandler) -> None:
	"""Guard для проверки аутентификации пользователя."""
	if not connection.user:
		logger.warning("User not found in connection")
		raise NotAuthorizedException
