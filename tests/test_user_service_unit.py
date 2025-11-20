"""Юнит тесты для UserService."""

import pytest

from src.application.services.user_service import UserService
from src.domain.entities.user import User
from src.domain.exceptions.user import (
	EmailSyntaxError,
	UserAlreadyExistsError,
	UserNotFoundError,
)
from tests.testcontainer import build_unit_test_container


@pytest.fixture
async def user_service():
	"""Фикстура для UserService с мок репозиторием."""
	container = build_unit_test_container()
	return container.resolve(UserService)


@pytest.mark.asyncio
async def test_create_user_success(user_service):
	"""Тест успешного создания пользователя."""
	user = User(
		email="test@gmail.com",
		password="password123",
		interests=["python", "testing"],
	)

	created_user = await user_service.create(user)

	assert created_user.email == "test@gmail.com"
	assert created_user.password == "password123"
	assert created_user.interests == ["python", "testing"]
	assert created_user.id is not None


@pytest.mark.asyncio
async def test_create_user_duplicate_email(user_service):
	"""Тест создания пользователя с дублирующимся email."""
	user = User(
		email="duplicate@gmail.com",
		password="password123",
		interests=[],
	)

	await user_service.create(user)

	# Попытка создать пользователя с тем же email должна вызвать ошибку
	with pytest.raises(UserAlreadyExistsError):
		await user_service.create(user)


@pytest.mark.asyncio
async def test_create_user_invalid_email(user_service):
	"""Тест создания пользователя с невалидным email."""
	user = User(
		email="invalid-email",
		password="password123",
		interests=[],
	)

	with pytest.raises(EmailSyntaxError):
		await user_service.create(user)


@pytest.mark.asyncio
async def test_get_by_email_success(user_service):
	"""Тест успешного получения пользователя по email."""
	user = User(
		email="getbyemail@gmail.com",
		password="password123",
		interests=["django"],
	)

	created_user = await user_service.create(user)
	found_user = await user_service.get_by_email("getbyemail@gmail.com")

	assert found_user.id == created_user.id
	assert found_user.email == "getbyemail@gmail.com"
	assert found_user.interests == ["django"]


@pytest.mark.asyncio
async def test_get_by_email_not_found(user_service):
	"""Тест получения несуществующего пользователя по email."""
	with pytest.raises(UserNotFoundError):
		await user_service.get_by_email("nonexistent@gmail.com")


@pytest.mark.asyncio
async def test_get_by_id_success(user_service):
	"""Тест успешного получения пользователя по ID."""
	user = User(
		email="getbyid@gmail.com",
		password="password123",
		interests=["fastapi"],
	)

	created_user = await user_service.create(user)
	found_user = await user_service.get_by_id(created_user.id)

	assert found_user.id == created_user.id
	assert found_user.email == "getbyid@gmail.com"
	assert found_user.interests == ["fastapi"]


@pytest.mark.asyncio
async def test_get_by_id_not_found(user_service):
	"""Тест получения несуществующего пользователя по ID."""
	from uuid import uuid4

	with pytest.raises(UserNotFoundError):
		await user_service.get_by_id(uuid4())


@pytest.mark.asyncio
async def test_update_interests_success(user_service):
	"""Тест успешного обновления интересов пользователя."""
	user = User(
		email="updateinterests@gmail.com",
		password="password123",
		interests=["python"],
	)

	created_user = await user_service.create(user)
	updated_user = await user_service.update_interests(
		created_user.id, ["python", "django", "fastapi"]
	)

	assert updated_user.id == created_user.id
	assert updated_user.email == "updateinterests@gmail.com"
	assert updated_user.interests == ["python", "django", "fastapi"]


@pytest.mark.asyncio
async def test_update_interests_not_found(user_service):
	"""Тест обновления интересов несуществующего пользователя."""
	from uuid import uuid4

	with pytest.raises(UserNotFoundError):
		await user_service.update_interests(uuid4(), ["python"])


@pytest.mark.asyncio
async def test_create_user_without_password(user_service):
	"""Тест создания пользователя без пароля (для OAuth)."""
	user = User(
		email="oauth@gmail.com",
		password=None,
		interests=[],
	)

	created_user = await user_service.create(user)

	assert created_user.email == "oauth@gmail.com"
	assert created_user.password is None


@pytest.mark.asyncio
async def test_create_user_empty_interests(user_service):
	"""Тест создания пользователя с пустым списком интересов."""
	user = User(
		email="emptyinterests@gmail.com",
		password="password123",
		interests=[],
	)

	created_user = await user_service.create(user)

	assert created_user.interests == []


@pytest.mark.asyncio
async def test_email_validation_edge_cases(user_service):
	"""Тест валидации email для различных случаев."""
	invalid_emails = [
		"not-an-email",
		"@gmail.com",
		"test@",
		"test..test@gmail.com",
		"test@gmail",
	]

	for invalid_email in invalid_emails:
		user = User(
			email=invalid_email,
			password="password123",
			interests=[],
		)
		with pytest.raises(EmailSyntaxError):
			await user_service.create(user)


@pytest.mark.asyncio
async def test_update_interests_empty_list(user_service):
	"""Тест обновления интересов пустым списком."""
	user = User(
		email="emptyupdate@gmail.com",
		password="password123",
		interests=["python"],
	)

	created_user = await user_service.create(user)
	updated_user = await user_service.update_interests(created_user.id, [])

	assert updated_user.interests == []
