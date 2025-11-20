from dataclasses import dataclass

from litestar.dto import DTOConfig, DataclassDTO

from src.domain.entities.article import Article


class ArticleDTO(DataclassDTO[Article]):
	"""DTO для статьи."""

	config = DTOConfig()


@dataclass
class ArticlePreview:
	"""DTO для короткого просмотра статьи при поиске или в ленте."""

	id: str
	title: str
	summary: str
	creation_date: str
	tags: list[str]
	source: str

	@classmethod
	def from_article(cls, article: Article) -> "ArticlePreview":
		"""Создает ArticlePreview из Article.

		Args:
			article (Article): Статья

		Returns:
			ArticlePreview: Предпросмотр статьи
		"""
		return cls(
			id=str(article.id),
			title=article.title,
			summary=article.get_summary(),
			creation_date=article.creation_date.isoformat(),
			tags=article.tags,
			source=article.source,
		)


class ArticlePreviewDTO(DataclassDTO[ArticlePreview]):
	"""DTO для короткого просмотра статьи."""

	config = DTOConfig()
