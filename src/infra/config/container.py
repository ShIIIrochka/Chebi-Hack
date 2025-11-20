# type: ignore

import os

from jam.aio import Jam
from punq import Container

from src.application.interfaces.jwt import IAuthProvider
from src.application.interfaces.repositories import (
	IArticleRepository,
	IUserRepository,
)
from src.application.interfaces.rss import IEntryParser, IRSSProvider
from src.application.services.article_service import ArticleService
from src.application.services.auth_service import AuthService
from src.application.services.llm_service import YandexGPTService
from src.application.services.oauth_service import OAuthService
from src.application.services.summarize_service import SummarizeService
from src.application.services.user_service import UserService
from src.infra.config import Config
from src.infra.providers.database import DatabaseProvider, IDatabaseProvider
from src.infra.providers.jwt import JWTProvider
from src.infra.providers.oauth import IOAuthProvider, YandexOAuthProvider
from src.infra.providers.opensearch import OpensearchProvider
from src.infra.providers.rss_indexer import RSSProvider
from src.infra.providers.rss_parser import EntryParser
from src.infra.repositories.article import ArticleRepository
from src.infra.repositories.user import UserRepository


def build_container() -> Container:
	"""Сборщик контейнера.

	Запускается перед стартом приложения и собирает все зависимости.
	"""
	container = Container()

	container.register(
		"config", instance=Config.load_config(os.getenv("CONFIG_PATH"))
	)
	config: Config = container.resolve("config")

	container.register(
		Jam,
		instance=Jam(
			config=os.getenv("CONFIG_PATH", "config.yml"),
		),
	)

	container.register(
		IOAuthProvider,
		instance=YandexOAuthProvider(
			jam=container.resolve(Jam),
		),
	)

	container.register(
		IAuthProvider,
		instance=JWTProvider(jam_instance=container.resolve(Jam)),
	)

	container.register(
		IDatabaseProvider,
		instance=DatabaseProvider(
			db_uri=config.db_uri,
			debug=config.debug,
		),
	)

	container.register(
		OpensearchProvider,
		instance=OpensearchProvider(
			host=config.opensearch_host,
			port=config.opensearch_port,
			username=config.opensearch_username,
			password=config.opensearch_password,
		),
	)

	container.register(
		IUserRepository,
		factory=lambda: UserRepository(),
	)

	container.register(
		IArticleRepository,
		factory=lambda: ArticleRepository(
			opensearch_provider=container.resolve(OpensearchProvider),
		),
	)

	container.register(
		UserService,
		factory=lambda: UserService(
			repository=container.resolve(IUserRepository),
		),
	)

	container.register(
		AuthService,
		factory=lambda: AuthService(
			auth_provider=container.resolve(IAuthProvider),
			access_exp=config.access_exp,
			refresh_exp=config.refresh_exp,
		),
	)

	container.register(
		OAuthService,
		factory=lambda: OAuthService(
			oauth_provider=container.resolve(IOAuthProvider)
		),
	)

	container.register(
		YandexGPTService,
		factory=lambda: YandexGPTService(
			api_key=config.yandex_api_key,
			folder_id=config.yandex_folder_id,
			api_url=config.yandex_api_url,
		),
	)

	container.register(
		SummarizeService,
		factory=lambda: SummarizeService(
			yandex_gpt_service=container.resolve(YandexGPTService)
		),
	)

	container.register(
		ArticleService,
		factory=lambda: ArticleService(
			repository=container.resolve(IArticleRepository),
		),
	)

	container.register(
		IEntryParser,
		factory=lambda: EntryParser(),
	)

	container.register(
		IRSSProvider,
		instance=RSSProvider(
			parser=container.resolve(IEntryParser),
			articles_limit=10000,
			timeout=36,
			rss_feeds=config.rss_feeds,
			article_service=container.resolve(ArticleService),
		),
	)
	return container
