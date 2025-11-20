import asyncio
import logging

from contextlib import AsyncExitStack

import feedparser
import httpx

from src.application.interfaces.rss import IEntryParser, IRSSProvider
from src.application.services.article_service import ArticleService
from src.domain.entities.article import Article


logger = logging.getLogger(__name__)


class RSSProvider(IRSSProvider):
	"""Провайдер RSS."""

	def __init__(
		self,
		parser: IEntryParser,
		article_service: ArticleService,
		rss_feeds: list[str],
		timeout: int = 30,
		articles_limit: int = 20,
		feed_interval: int = 600,
	) -> None:
		"""Конструктор.

		Args:
			parser (IEntryParser): Парсер RSS-записей
			article_service (ArticleService): Сервис для работы с статьями
			rss_feeds (list[str]): Список URL RSS-каналов
			timeout (int): Таймаут для HTTP-запросов
			articles_limit (int): Максимальное количество статей для индексации
			feed_interval (int): Интервал обновления RSS-каналов
		"""
		self._timeout = httpx.Timeout(timeout)
		self._limit = articles_limit
		self._parser = parser
		self._article_service = article_service
		self._rss_feeds = rss_feeds
		self._feed_interval = feed_interval

		self._running = False
		self._stack = AsyncExitStack()
		self._tg: asyncio.TaskGroup | None = None

	async def index_single_feed(
		self, feed_url: str, articles: list[Article]
	) -> None:
		"""Индексирует статьи из отдельного rss фида.

		Args:
			feed_url (str): URL RSS-канала
			articles (list[Article]): Список статей для индексации
		"""
		try:
			logger.info(f"Indexing RSS feed: {feed_url}")
			articles = await self._article_service.index_from_rss(articles)
			if articles:
				logger.info(f"Indexed {len(articles)} articles from {feed_url}")
		except Exception as e:
			logger.error(f"Error indexing feed {feed_url}: {e}", exc_info=True)

	async def fetch_articles(self, rss_url: str) -> list[Article]:
		"""Получает статьи из RSS-канала.

		Args:
			rss_url (str): URL RSS-канала.

		Returns:
			list[Article]: Список статей.
		"""
		try:
			async with httpx.AsyncClient(
				timeout=self._timeout, follow_redirects=True
			) as client:
				try:
					response = await client.get(rss_url)
					response.raise_for_status()
				except (httpx.TimeoutException, httpx.ConnectTimeout) as e:
					logger.error(f"Timeout fetching {rss_url}: {e}")
					return []
				except httpx.HTTPStatusError as e:
					logger.error(
						f"HTTP error fetching {rss_url}: {e.response.status_code}"
					)
					return []
				except httpx.RequestError as e:
					logger.error(f"Request error fetching {rss_url}: {e}")
					return []
		except Exception as e:
			logger.error(f"Failed to fetch RSS feed {rss_url}: {e}")
			return []

		try:
			feed = feedparser.parse(response.content)
		except Exception as e:
			logger.error(f"Failed to parse RSS feed {rss_url}: {e}")
			return []

		entries = feed.entries
		if not entries:
			return []

		articles: list[Article] = []
		for entry in entries[: self._limit]:
			try:
				link = entry.get("link") or entry.get("id") or ""
				if not link:
					continue

				text = self._parser.extract_text(entry)

				article = Article(
					title=self._parser.extract_title(entry),
					text=text,
					creation_date=self._parser.extract_date(entry),
					tags=self._parser.extract_tags(entry),
					source=link,
				)
				articles.append(article)
			except Exception as e:
				logger.error(f"Failed to parse entry from {rss_url}: {e}")

		return articles

	async def _feed_loop(self, feed_url: str) -> None:
		"""Отдельный цикл для одного RSS фида."""
		while self._running:
			try:
				articles = await self.fetch_articles(feed_url)
				if articles:
					await self.index_single_feed(
						feed_url=feed_url,
						articles=articles,
					)
			except asyncio.CancelledError:
				raise
			except Exception as e:
				logger.error(f"Feed loop ({feed_url}) error: {e}")
			finally:
				if self._running:
					await asyncio.sleep(self._feed_interval)

	async def start(self) -> None:
		"""Запускает RSS-индексатор."""
		if self._running:
			return

		self._running = True
		self._tg = asyncio.TaskGroup()
		await self._stack.enter_async_context(self._tg)

		for feed in self._rss_feeds:
			self._tg.create_task(self._feed_loop(feed))

		logger.info(f"RSSProvider started: {len(self._rss_feeds)} feeds")

	async def stop(self) -> None:
		"""Останавливает RSS-индексатор."""
		if not self._running:
			return

		self._running = False
		await self._stack.aclose()
		logger.info("RSSProvider stopped")
