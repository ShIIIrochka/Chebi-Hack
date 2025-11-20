from __future__ import annotations

import os

from dataclasses import dataclass, field
from typing import final

import yaml


@final
@dataclass
class Config:
	"""Конфигурация приложения."""

	debug: bool
	db_uri: str
	app_domain: str
	yandex_api_key: str
	yandex_folder_id: str
	refresh_exp: int = 60 * 60 * 24 * 7
	access_exp: int = 60 * 60
	yandex_api_url: str = (
		"https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
	)
	opensearch_host: str = "localhost"
	opensearch_port: int = 9200
	opensearch_username: str = "admin"
	opensearch_password: str = "admin"
	rss_feeds: list[str] = field(
		default_factory=lambda: [
			"https://dev.to/feed",
			"https://blog.cloudflare.com/rss/",
			"https://vercel.com/changelog/feed",
		]
	)

	@classmethod
	def load_config(cls, path: str) -> Config:
		"""Загрузка конфига приложения."""
		with open(path) as file:
			config_text = file.read()
		config_text = os.path.expandvars(config_text)
		config = yaml.safe_load(config_text)["app"]
		return Config(**config)
