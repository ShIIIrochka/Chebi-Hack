import logging

import httpx


logger = logging.getLogger(__name__)


class YandexGPTService:
	"""YandexGPT service."""

	def __init__(self, api_key: str, folder_id: str, api_url: str) -> None:
		"""Конструктор.

		Args:
			api_key: YandexGPT API key.
			folder_id: YandexGPT folder ID.
			api_url: YandexGPT API URL.
		"""
		self.api_key = api_key
		self.folder_id = folder_id
		self.api_url = api_url
		self.headers = {
			"Authorization": f"Api-Key {self.api_key}",
			"Content-Type": "application/json",
		}

	async def summarize_text(
		self, text: str, max_tokens: int = 1000
	) -> str | None:
		"""Суммаризация текста с помощью Yandex GPT."""
		prompt = self._build_summarization_prompt(text=text)

		payload = {
			"modelUri": "gpt://b1grlh2bqatdjmcl9tt0/yandexgpt/latest",
			"completionOptions": {
				"stream": False,
				"temperature": 0.3,
				"maxTokens": 1000,
			},
			"messages": [
				{
					"role": "system",
					"text": "Ты - опытный редактор. Создай качественное краткое изложение текста на русском языке.",
				},
				{"role": "user", "text": prompt},
			],
		}

		try:
			async with httpx.AsyncClient(timeout=30.0) as client:
				response = await client.post(
					self.api_url, headers=self.headers, json=payload
				)
				response.raise_for_status()

				result = response.json()
				return result["result"]["alternatives"][0]["message"]["text"]

		except httpx.HTTPError as e:
			logger.error(f"HTTP error during Yandex GPT call: {e}")
			return None

		except Exception as e:
			logger.error(f"Unexpected error during Yandex GPT call: {e}")
			return None

	def _build_summarization_prompt(
		self, text: str, max_text_length: int = 12000
	) -> str:
		# Создание промпта для суммаризации
		# Ограничение длины текста для суммаризации
		short_text = (
			text[:max_text_length] if len(text) > max_text_length else text
		)
		return f"""
		Создай краткое изложение следующего текста. Требования:
		- Выдели основные идеи и ключевые моменты
		- Сохрани важные факты и цифры
		- Используй ясный и лаконичный язык
		- Объем: примерно 2 - 4 предложения
		- Ответ должен быть на русском языке

		Текст для суммаризации:
		{short_text}
		"""

	def _extract_summary(self, response: dict) -> str:
		"""Извлекает суммаризацию из ответа API."""
		try:
			return response["result"]["alternatives"][0]["message"]["text"]
		except (KeyError, IndexError):
			raise Exception("Неверный формат ответа от YandexGPT")
