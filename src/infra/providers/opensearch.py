import logging
import ssl

from opensearchpy import AIOHttpConnection, AsyncOpenSearch


logger = logging.getLogger(__name__)


class OpensearchProvider:
	"""Провайдер OpenSearch."""

	def __init__(
		self, host: str, port: int, username: str, password: str
	) -> None:
		"""Конструктор.

		Args:
		    host (str): Хост OpenSearch
		    port (int): Порт OpenSearch
		    username (str): Имя пользователя для аутентификации
		    password (str): Пароль для аутентификации
		"""
		self.hosts = [{"host": host, "port": port}]
		self.auth = (f"{username}", f"{password}")
		self._client: AsyncOpenSearch | None = None
		self.index_name = "articles"

	@property
	def client(self) -> AsyncOpenSearch:
		"""Получить клиент OpenSearch.

		Returns:
			AsyncOpenSearch: Клиент OpenSearch
		"""
		if self._client is None:
			self._client = self._build_client()
		return self._client

	def _build_client(self) -> AsyncOpenSearch:
		"""Создать клиент OpenSearch.

		Returns:
			AsyncOpenSearch: Клиент OpenSearch
		"""
		self._create_ssl_context()
		return AsyncOpenSearch(
			hosts=self.hosts,
			http_auth=self.auth,
			use_ssl=True,
			verify_certs=False,
			ssl_assert_hostname=False,
			ssl_show_warn=False,
			connection_class=AIOHttpConnection,
		)

	async def ensure_index(self) -> None:
		"""Создать индекс, если он не существует."""
		try:
			if not await self.client.indices.exists(index=self.index_name):
				body = self._build_index_body()
				await self.client.indices.create(
					index=self.index_name, body=body
				)
		except Exception as e:
			logger.warning(str(e))

	def _build_index_body(self) -> dict:
		"""Возвращает mapping + settings для индекса."""
		return {
			"mappings": self._build_mapping(),
		}

	def _create_ssl_context(self) -> ssl.SSLContext:
		context = ssl.create_default_context()
		context.check_hostname = False
		context.verify_mode = ssl.CERT_NONE
		return context

	def _build_mapping(self) -> dict:
		return {
			"properties": {
				"id": {"type": "keyword"},
				"title": {
					"type": "text",
					"analyzer": "standard",
					"fields": {"keyword": {"type": "keyword"}},
				},
				"text": {"type": "text", "analyzer": "standard"},
				"creation_date": {"type": "date"},
				"tags": {"type": "keyword"},
				"source": {"type": "keyword"},
				"views_count": {"type": "integer"},
				"expires_at": {"type": "date"},
			},
		}
