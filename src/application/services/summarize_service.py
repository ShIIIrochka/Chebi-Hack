from src.application.services.llm_service import YandexGPTService


class SummarizeService:
	"""Summarize article.

	Args:
		text: article text

	Returns:
		summarized article text
	"""

	def __init__(self, yandex_gpt_service: YandexGPTService):
		"""Summarize article."""
		self.yandex_gpt = yandex_gpt_service

	def _preprocess_text(self, text: str, max_text_length: int = 12000) -> str:
		text = " ".join(text.split())

		if len(text) >= max_text_length:
			text = text[:max_text_length]

		return text

	async def summarize_article(self, text: str, max_tokens: int = 1000) -> str:
		"""Summarize article.

		Args:
			text: article text
			max_tokens: maximum number of tokens to summarize

		Returns:
			summarized article text
		"""
		processed_text = self._preprocess_text(text)

		summary = await self.yandex_gpt.summarize_text(
			processed_text, max_tokens=max_tokens
		)

		if summary is None:
			return "Summarization failed"

		return summary
