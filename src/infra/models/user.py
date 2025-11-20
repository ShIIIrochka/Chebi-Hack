from tortoise import Model, fields

from src.domain.entities.user import User as UserEntity


class User(Model):
	"""Модель пользователя."""

	id = fields.UUIDField(pk=True)
	email = fields.CharField(max_length=255, unique=True)
	password = fields.CharField(max_length=255, null=True)
	interests = fields.JSONField(default=list)
	created_at = fields.DatetimeField(auto_now_add=True)
	updated_at = fields.DatetimeField(auto_now=True)

	def to_entity(self) -> UserEntity:
		"""Перевод из ORM в Entity."""
		return UserEntity(
			id=self.id,
			email=self.email,
			password=self.password,
			interests=self.interests or [],
			created_at=self.created_at,
			updated_at=self.updated_at,
		)
