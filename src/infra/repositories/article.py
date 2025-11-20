import hashlib
import logging

from datetime import datetime
from uuid import UUID

from opensearchpy import NotFoundError

from src.application.interfaces.repositories import IArticleRepository
from src.domain.entities.article import Article
from src.infra.providers.opensearch import OpensearchProvider


logger = logging.getLogger(__name__)


class ArticleRepository(IArticleRepository):
	"""Репозиторий для работы со статьями в OpenSearch."""

	def __init__(self, opensearch_provider: OpensearchProvider) -> None:
		"""Конструктор.

		Args:
			opensearch_provider (OpensearchProvider): Провайдер OpenSearch
		"""
		self._opensearch = opensearch_provider
		self._index = "articles"

	async def add(self, article: Article) -> Article:
		"""Индексирует статью в OpenSearch.

		Если статья с таким source уже существует, она будет обновлена новой версией.
		Использует детерминированный _id на основе source для предотвращения дубликатов.

		Args:
			article (Article): Доменная сущность статьи

		Returns:
			Article: Индексированная статья
		"""
		from datetime import timedelta

		expires_at = article.creation_date + timedelta(days=13 * 30)

		# Генерируем детерминированный _id на основе source
		# Это гарантирует, что одна и та же статья всегда имеет один и тот же _id
		doc_id = self._generate_doc_id(article.source)

		# Генерируем детерминированный UUID на основе source для предотвращения дублирования
		# Это гарантирует, что даже при параллельных запросах все получат один и тот же UUID
		deterministic_uuid = self._generate_deterministic_uuid(article.source)

		# Получаем существующие данные для сохранения views_count и id
		existing_views = 0
		existing_id = str(
			deterministic_uuid
		)  # Используем детерминированный UUID
		try:
			resp = await self._opensearch.client.get(
				index=self._index, id=doc_id
			)
			if "_source" in resp:
				existing_views = resp["_source"].get("views_count", 0)
				# Сохраняем существующий UUID, если документ уже существует
				# Это гарантирует, что одна и та же статья всегда имеет один и тот же UUID
				if "id" in resp["_source"]:
					existing_id = resp["_source"]["id"]
		except NotFoundError:
			# Документ не существует, используем детерминированный UUID
			pass
		except Exception as e:
			logger.warning(f"Error checking existing document: {e}")

		# Сохраняем UUID в поле id документа
		# Если документ уже существует, используем существующий UUID
		# Это позволяет искать статьи по UUID через get_by_id
		document = {
			"id": existing_id,
			"title": article.title,
			"text": article.text,
			"creation_date": article.creation_date.isoformat(),
			"tags": article.tags,
			"source": article.source,
			"views_count": existing_views,  # сохраняем просмотры
			"expires_at": expires_at.isoformat(),
		}

		# Используем index для создания/обновления документа
		# Это предотвращает конфликты версий при параллельной индексации
		# Если документ существует, он будет перезаписан
		try:
			await self._opensearch.client.index(
				index=self._index,
				id=doc_id,
				body=document,
				refresh=True,  # Обновляем индекс для немедленного доступа
			)
		except Exception as e:
			# Если возникла ошибка, пробуем обновить через update
			logger.warning(f"Error indexing document, trying update: {e}")
			try:
				await self._opensearch.client.update(
					index=self._index,
					id=doc_id,
					body={
						"doc": document,
					},
					refresh=True,
					retry_on_conflict=3,  # Повторяем при конфликте версий
				)
			except Exception as update_error:
				logger.error(f"Error updating document: {update_error}")
				raise

		# Получаем сохраненный документ из базы, чтобы вернуть Article с правильным ID
		try:
			resp = await self._opensearch.client.get(
				index=self._index, id=doc_id
			)
			if "_source" in resp:
				# Возвращаем Article с ID из базы данных
				return Article.from_raw(resp["_source"])
		except Exception as e:
			logger.warning(f"Error retrieving saved document: {e}")
			# В случае ошибки возвращаем Article с ID, который мы сохранили
			return Article(
				id=UUID(existing_id),
				title=article.title,
				text=article.text,
				creation_date=article.creation_date,
				tags=article.tags,
				source=article.source,
			)

	def _generate_doc_id(self, source: str) -> str:
		"""Генерирует детерминированный ID документа на основе source.

		Args:
			source (str): URL источника статьи

		Returns:
			str: Детерминированный ID документа
		"""
		# Используем SHA256 для генерации стабильного хеша
		hash_obj = hashlib.sha256(source.encode("utf-8"))
		hash_hex = hash_obj.hexdigest()
		# Используем первые 32 символа хеша как UUID-подобный ID
		return f"{hash_hex[:8]}-{hash_hex[8:12]}-{hash_hex[12:16]}-{hash_hex[16:20]}-{hash_hex[20:32]}"

	def _generate_deterministic_uuid(self, source: str) -> UUID:
		"""Генерирует детерминированный UUID на основе source.

		Args:
			source (str): URL источника статьи

		Returns:
			UUID: Детерминированный UUID
		"""
		# Используем SHA256 для генерации стабильного хеша
		hash_obj = hashlib.sha256(source.encode("utf-8"))
		hash_hex = hash_obj.hexdigest()
		# Формируем UUID из хеша (UUID требует 32 hex символа)
		uuid_str = f"{hash_hex[:8]}-{hash_hex[8:12]}-{hash_hex[12:16]}-{hash_hex[16:20]}-{hash_hex[20:32]}"
		return UUID(uuid_str)

	async def get_by_id(self, article_id: UUID) -> Article | None:
		"""Получает статью по ID.

		Ищет статью по полю id в документе, так как _id теперь основан на source.

		Args:
			article_id (UUID): ID статьи

		Returns:
			Article | None: Статья или None, если не найдена
		"""
		doc_id = str(article_id)

		try:
			# Ищем по полю id в документе, так как _id теперь основан на source
			# Используем term query для точного совпадения keyword поля
			resp = await self._opensearch.client.search(
				index=self._index,
				body={
					"query": {"term": {"id": doc_id}},
					"size": 1,
				},
			)

			hits = resp.get("hits", {}).get("hits", [])
			if hits:
				return Article.from_raw(hits[0]["_source"])
			else:
				logger.warning(
					f"Article with id {doc_id} not found in search results"
				)

		except Exception as e:
			logger.error(
				f"Error get_by_id search for {doc_id}: {e}", exc_info=True
			)

		return None

	async def get_by_link(self, link: str) -> Article | None:
		"""Получает статью по ссылке.

		Args:
			link (str): URL статьи

		Returns:
			Article | None: Статья или None, если не найдена
		"""
		try:
			query = {"query": {"term": {"source": link}}, "size": 1}
			response = await self._opensearch.client.search(
				index=self._index, body=query
			)
			if (
				response
				and "hits" in response
				and "hits" in response["hits"]
				and len(response["hits"]["hits"]) > 0
			):
				return Article.from_raw(response["hits"]["hits"][0]["_source"])
		except Exception:
			pass
		return None

	async def get_existing_sources(self, sources: list[str]) -> set[str]:
		"""Получает множество существующих источников.

		Args:
			sources (list[str]): Список URL для проверки

		Returns:
			set[str]: Множество существующих источников
		"""
		if not sources:
			return set()

		try:
			# Оптимизированная проверка через один запрос terms query
			query = {
				"query": {"terms": {"source": sources}},
				"_source": ["source"],
				"size": len(sources),
			}
			response = await self._opensearch.client.search(
				index=self._index, body=query
			)

			existing = set()
			if response and "hits" in response and "hits" in response["hits"]:
				for hit in response["hits"]["hits"]:
					if "_source" in hit and "source" in hit["_source"]:
						existing.add(hit["_source"]["source"])

			return existing
		except Exception as e:
			logger.error(f"Error checking existing sources: {e}", exc_info=True)
			return set()

	async def search(
		self,
		search_text: str | None = None,
		date_from: datetime | None = None,
		date_to: datetime | None = None,
		tags: list[str] | None = None,
		source: str | None = None,
		limit: int = 20,
		offset: int = 0,
	) -> list[Article]:
		"""Поиск статей с фильтрацией.

		Args:
			search_text (str | None): Текст для поиска
			date_from (datetime | None): Начальная дата фильтрации
			date_to (datetime | None): Конечная дата фильтрации
			tags (list[str] | None): Список тегов для фильтрации
			source (str | None): Фильтр по источнику (частичное совпадение)
			limit (int): Лимит результатов
			offset (int): Смещение для пагинации

		Returns:
			list[Article]: Список найденных статей
		"""
		query = {"bool": {"should": [], "filter": []}}

		if search_text:
			query["bool"]["should"].append(
				{
					"multi_match": {
						"query": search_text,
						"fields": ["title^3", "text"],
						"type": "best_fields",
						"fuzziness": "AUTO",
					}
				}
			)

		date_filter = {}
		if date_from:
			date_filter["gte"] = date_from.isoformat()
		if date_to:
			date_filter["lte"] = date_to.isoformat()
		if date_filter:
			query["bool"]["filter"].append(
				{"range": {"creation_date": date_filter}}
			)

		if tags:
			query["bool"]["should"].append({"terms": {"tags": tags}})

		if source:
			query["bool"]["filter"].append(
				{
					"query_string": {
						"default_field": "source",
						"query": f"*{source}*",
					}
				}
			)

		if not query["bool"]["should"] and not query["bool"]["filter"]:
			query = {"match_all": {}}
		elif not query["bool"]["should"]:
			query = {"bool": {"filter": query["bool"]["filter"]}}
		else:
			query["bool"]["minimum_should_match"] = 1

		search_body = {
			"query": query,
			"from": offset,
			"size": limit,
			"sort": [
				{"_score": "desc"},
				{"views_count": "desc"},
				{"creation_date": "desc"},
			],
		}

		response = await self._opensearch.client.search(
			index=self._index,
			body=search_body,
		)

		articles = self._parse_hits(response)

		if not articles:
			fallback_body = {
				"query": {"match_all": {}},
				"from": offset,
				"size": limit,
				"sort": [{"creation_date": "desc"}],
			}
			response = await self._opensearch.client.search(
				index=self._index,
				body=fallback_body,
			)
			articles = self._parse_hits(response)
		return articles

	async def get_popular(
		self,
		limit: int = 20,
		offset: int = 0,
	) -> list[Article]:
		"""Получает наиболее популярные статьи.

		Args:
			limit (int): Лимит результатов
			offset (int): Смещение для пагинации

		Returns:
			list[Article]: Список популярных статей
		"""
		search_body = {
			"query": {"match_all": {}},
			"from": offset,
			"size": limit,
			"sort": [
				{"views_count": {"order": "desc"}},
				{"creation_date": {"order": "desc"}},
			],
		}

		response = await self._opensearch.client.search(
			index=self._index,
			body=search_body,
		)

		return self._parse_hits(response)

	async def increment_views(self, article_id: UUID) -> None:
		"""Увеличивает счетчик просмотров статьи.

		Сначала находит документ по полю id, затем обновляет по _id.

		Args:
			article_id (UUID): ID статьи.
		"""
		doc_id = str(article_id)

		try:
			# Находим документ по полю id, чтобы получить его _id
			resp = await self._opensearch.client.search(
				index=self._index,
				body={
					"query": {
						"bool": {
							"must": [
								{
									"term": {
										"id": {
											"value": doc_id,
											"case_insensitive": False,
										}
									}
								}
							]
						}
					},
					"size": 1,
				},
			)

			hits = resp.get("hits", {}).get("hits", [])
			if hits:
				# Получаем _id документа для обновления
				doc_opensearch_id = hits[0]["_id"]
				await self._opensearch.client.update(
					index=self._index,
					id=doc_opensearch_id,
					body={"script": {"source": "ctx._source.views_count += 1"}},
				)
		except Exception as e:
			logger.error(
				f"Error incrementing views for article {article_id}: {e}",
				exc_info=True,
			)

	async def search_by_user_interests(
		self, interests: list[str], limit: int = 20, offset: int = 20
	) -> list[Article]:
		"""Поиск исходя из интересов пользователя.

		Args:
			interests (list[str[): Интересы пользователя
			limit (int): Ограничение на кол-во возвращаемых значений
			offset (int): Смещение для пагинации

		Returns:
			list[Article]: Список из статей
		"""
		should_queries = []

		for term in interests:
			should_queries.append(
				{
					"bool": {
						"must": [
							{"terms": {"tags": [term]}},
							{
								"multi_match": {
									"query": term,
									"fields": ["title^3", "text"],
									"fuzziness": "AUTO",
								}
							},
						],
						"boost": 5,
					}
				}
			)

		should_queries.append(
			{
				"terms": {
					"tags": interests,
					"boost": 3,
				}
			}
		)

		should_queries.append(
			{
				"multi_match": {
					"query": " ".join(interests),
					"fields": ["title^3", "text"],
					"fuzziness": "AUTO",
					"boost": 1,
				}
			}
		)

		query = {
			"bool": {
				"should": should_queries,
				"minimum_should_match": 1,
			}
		}

		search_body = {
			"query": query,
			"from": offset,
			"size": limit,
			"sort": [
				{"_score": "desc"},
				{"creation_date": "desc"},
			],
		}

		response = await self._opensearch.client.search(
			index=self._index,
			body=search_body,
		)

		articles = self._parse_hits(response)

		if not articles:
			response = await self._opensearch.client.search(
				index=self._index,
				body={
					"query": {"match_all": {}},
					"from": offset,
					"size": limit,
				},
			)
			return self._parse_hits(response)

		return articles

	def _parse_hits(self, response: dict) -> list[Article]:
		articles = []
		for hit in response["hits"]["hits"]:
			source = hit["_source"]
			articles.append(Article.from_raw(source))
		return articles
