import logging
import sys


def setup_logging(level: str = "DEBUG") -> None:
	"""Конфигурирует логирование.

	Args:
	 level (str): Уровень логирования.
	"""
	log_format = "[%(asctime)s] [%(levelname)s] %(name)s: %(message)s"
	date_format = "%Y-%m-%d %H:%M:%S"
	logging.basicConfig(
		format=log_format,
		datefmt=date_format,
		stream=sys.stdout,
		level=getattr(logging, level.upper()),
	)
	tortoise_logger = logging.getLogger("tortoise.db_client")
	tortoise_logger.setLevel(logging.DEBUG)
	tortoise_logger.propagate = True
	uvicorn_logger = logging.getLogger("uvicorn")
	uvicorn_logger.setLevel(logging.DEBUG)
	uvicorn_logger.propagate = False
