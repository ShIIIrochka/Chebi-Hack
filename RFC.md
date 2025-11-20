# RFC: T-Новости Backend

## 1. Обзор

**Название проекта:** T-Новости Backend  
**Версия:** 1.0.0  
**Дата:** 2024  
**Статус:** В разработке

### 1.1. Описание

T-Новости Backend - это REST API сервис для агрегации новостей из RSS-каналов с поддержкой персонализации контента на основе интересов пользователей. Система предоставляет функционал поиска, фильтрации и AI-сводок статей.

### 1.2. Цели проекта

- Агрегация новостей из множества RSS-источников
- Персонализация ленты новостей на основе интересов пользователя
- Полнотекстовый поиск по статьям с фильтрацией
- Генерация AI-сводок статей
- Аутентификация через JWT и OAuth (Yandex)

## 2. Архитектура

### 2.1. Архитектурный стиль

Проект использует **Clean Architecture** (Чистая архитектура) с разделением на слои:

- **Domain Layer** - доменные сущности и бизнес-логика
- **Application Layer** - сервисы приложения и DTO
- **Infrastructure Layer** - реализация репозиториев и внешних интеграций
- **API Layer** - HTTP контроллеры и middleware

### 2.2. Технологический стек

- **Framework:** Litestar 2.18.0
- **Language:** Python 3.13+
- **Database:** PostgreSQL (Tortoise ORM)
- **Search Engine:** OpenSearch 1.3.0
- **DI Container:** Punq
- **Authentication:** JWT (Jam)
- **OAuth:** Yandex OAuth 2.0
- **AI Service:** Yandex GPT API
- **RSS Parsing:** feedparser

### 2.3. C4 Диаграммы

Диаграммы архитектуры находятся в файле `RFC.c4` в формате PlantUML:

1. **C4_Context** - Контекстная диаграмма системы
2. **C4_Container** - Контейнерная диаграмма
3. **C4_Component_WebApp** - Компонентная диаграмма Web Application
4. **C4_Component_RSSIndexer** - Компонентная диаграмма RSS Indexer
5. **C4_Deployment** - Диаграмма развертывания
6. **C4_SystemLandscape** - Системная ландшафтная диаграмма

Для просмотра диаграмм используйте PlantUML или интегрированные инструменты (VS Code, IntelliJ IDEA).

## 3. Основные компоненты

### 3.1. API Layer (`src/api/`)

#### 3.1.1. Контроллеры

**AuthController** (`/v1/auth`)
- `POST /register` - Регистрация пользователя
- `POST /login` - Вход в систему
- `POST /refresh` - Обновление токенов
- `GET /yandex/auth-url` - Получение OAuth URL
- `POST /yandex/authorize` - OAuth авторизация

**ArticleController** (`/v1/articles`)
- `GET /{id}` - Получение статьи по ID
- `GET /` - Получение персонализированной ленты
- `GET /search` - Поиск статей с фильтрацией
- `POST /{id}/summarize` - Генерация AI-сводки

**UserController** (`/v1/users`)
- `GET /me` - Информация о текущем пользователе
- `POST /interests/set` - Установка интересов пользователя
- `GET /history` - История поиска (заглушка)

#### 3.1.2. Middleware

- **AuthMiddleware** - Извлечение и валидация JWT токенов
- **AuthGuard** - Защита эндпоинтов, требующих аутентификации

### 3.2. Application Layer (`src/application/`)

#### 3.2.1. Services

**AuthService**
- Генерация JWT токенов (access/refresh)
- Обновление токенов
- Аутентификация пользователей

**UserService**
- Создание пользователей
- Получение пользователя по email
- Обновление интересов пользователя

**ArticleService**
- Индексация статей из RSS
- Получение статьи по ID
- Поиск статей с фильтрацией (дата, теги, источник)
- Получение персонализированной ленты
- Получение популярных статей

**OAuthService**
- Интеграция с Yandex OAuth
- Получение email пользователя из OAuth провайдера

**SummarizeService**
- Генерация AI-сводок статей через Yandex GPT
- Предобработка текста перед отправкой в LLM

#### 3.2.2. DTOs

- `ArticleDTO` - Полная информация о статье
- `ArticlePreview` - Превью статьи для ленты
- `UserDTO` - Информация о пользователе
- `JWTTokens` - Access и refresh токены
- `CreateUserDTO` - Данные для регистрации
- `LoginUserDTO` - Данные для входа
- `SetInterestsDTO` - Интересы пользователя

#### 3.2.3. Interfaces

- `IArticleRepository` - Интерфейс репозитория статей
- `IUserRepository` - Интерфейс репозитория пользователей
- `IAuthProvider` - Интерфейс JWT провайдера
- `IOAuthProvider` - Интерфейс OAuth провайдера
- `IRSSProvider` - Интерфейс RSS индексатора
- `IEntryParser` - Интерфейс парсера RSS записей

### 3.3. Domain Layer (`src/domain/`)

#### 3.3.1. Entities

**Article**
- `id: UUID`
- `title: str`
- `text: str`
- `creation_date: datetime`
- `tags: list[str]`
- `source: str` (URL источника)
- Методы:
  - `get_summary(max_length)` - Генерация краткого описания
  - `from_raw(data)` - Создание из словаря

**User**
- `id: UUID`
- `email: str`
- `password: str | None` (опционально для OAuth)
- `interests: list[str]`
- `created_at: datetime`
- `updated_at: datetime`
- Методы:
  - `create(email, password, interests)` - Фабричный метод

#### 3.3.2. Value Objects

- `AuthPayload` - Полезная нагрузка JWT токена
- `JWT` - JWT токены (access/refresh)
- `Date` - Обертка для дат

#### 3.3.3. Exceptions

- `ArticleNotFoundError`
- `UserNotFoundError`
- `UserAlreadyExistsError`
- `EmailSyntaxError`
- `EmailCouldNotBeFetchedError`

### 3.4. Infrastructure Layer (`src/infra/`)

#### 3.4.1. Repositories

**ArticleRepository**
- Реализация `IArticleRepository`
- Использует OpenSearch для полнотекстового поиска
- Использует PostgreSQL для метаданных
- Методы:
  - `add(article)` - Добавление/обновление статьи
  - `get_by_id(id)` - Получение по ID
  - `search(...)` - Поиск с фильтрацией
  - `get_popular(...)` - Популярные статьи
  - `search_by_user_interests(...)` - Поиск по интересам
  - `increment_views(id)` - Увеличение счетчика просмотров

**UserRepository**
- Реализация `IUserRepository`
- Использует Tortoise ORM для работы с PostgreSQL
- Методы:
  - `add(user)` - Создание пользователя
  - `get_by_id(id)` - Получение по ID
  - `get_by_email(email)` - Получение по email
  - `update_interests(user_id, interests)` - Обновление интересов

#### 3.4.2. Providers

**DatabaseProvider**
- Управление подключением к PostgreSQL
- Инициализация Tortoise ORM
- Миграции через Aerich

**OpensearchProvider**
- Подключение к OpenSearch
- Создание индексов
- Конфигурация маппингов

**JWTProvider**
- Генерация JWT токенов
- Валидация токенов
- Использует библиотеку Jam

**YandexOAuthProvider**
- Интеграция с Yandex OAuth API
- Получение access token
- Получение информации о пользователе

**YandexGPTService**
- Интеграция с Yandex GPT API
- Генерация сводок статей
- Обработка ошибок API

**RSSProvider**
- Фоновый процесс индексации RSS-каналов
- Периодический опрос RSS-источников
- Параллельная обработка нескольких каналов
- Конфигурируемый интервал обновления

**EntryParser**
- Парсинг RSS записей
- Извлечение заголовка, текста, даты, тегов
- Обработка различных форматов RSS

## 4. Потоки данных

### 4.1. Регистрация пользователя

```
Frontend -> POST /v1/auth/register
  -> AuthController.register()
  -> UserService.create()
  -> UserRepository.add()
  -> PostgreSQL
  -> AuthService.auth_user()
  -> JWTProvider.generate_tokens()
  -> Response (JWT tokens + cookies)
```

### 4.2. OAuth авторизация

```
Frontend -> GET /v1/auth/yandex/auth-url
  -> OAuthService.get_auth_url()
  -> YandexOAuthProvider.get_auth_url()
  -> Redirect URL

Frontend -> POST /v1/auth/yandex/authorize?code=...
  -> OAuthService.fetch_user_email()
  -> YandexOAuthProvider.fetch_user_email()
  -> Yandex OAuth API
  -> UserService.get_by_email() или create()
  -> AuthService.auth_user()
  -> Response (JWT tokens)
```

### 4.3. Индексация RSS

```
RSSProvider (фоновый процесс)
  -> fetch_articles(rss_url)
  -> HTTP GET RSS feed
  -> EntryParser.parse()
  -> Article entities
  -> ArticleService.index_from_rss()
  -> ArticleRepository.add()
  -> OpenSearch (индексация)
  -> PostgreSQL (метаданные)
```

### 4.4. Получение персонализированной ленты

```
Frontend -> GET /v1/articles?limit=100&offset=0
  -> ArticleController.get_articles()
  -> AuthGuard (проверка JWT)
  -> ArticleService.get_articles_feed(user)
  -> ArticleRepository.search_by_user_interests()
  -> OpenSearch (поиск по интересам)
  -> Response (ArticlePreview[])
```

### 4.5. Поиск статей

```
Frontend -> GET /v1/articles/search?search_text=...&tags=...&date=m
  -> ArticleController.search_articles()
  -> ArticleService.search_articles()
  -> ArticleRepository.search()
  -> OpenSearch (полнотекстовый поиск + фильтры)
  -> Response (ArticlePreview[])
```

### 4.6. Генерация AI-сводки

```
Frontend -> POST /v1/articles/{id}/summarize
  -> ArticleController.summarize_article()
  -> ArticleService.get_article(id)
  -> SummarizeService.summarize_article()
  -> YandexGPTService.summarize_text()
  -> Yandex GPT API
  -> Response (summary text)
```

## 5. Безопасность

### 5.1. Аутентификация

- **JWT токены:** Access token (1 час) и Refresh token (7 дней)
- **Хранение refresh token:** HttpOnly cookie с флагом SameSite=Strict
- **Access token:** Передается в заголовке `Authorization: Bearer {token}`
- **OAuth:** Поддержка Yandex OAuth 2.0

### 5.2. Защита эндпоинтов

- **AuthGuard:** Защищает эндпоинты, требующие аутентификации
- **CORS:** Настроен для разрешенных доменов
- **Валидация:** DTO валидация входных данных

### 5.3. Хранение паролей

- Пароли хешируются (реализация через Tortoise ORM)
- OAuth пользователи не имеют паролей

## 6. Конфигурация

### 6.1. Переменные окружения

- `CONFIG_PATH` - Путь к файлу конфигурации
- `DB_URI` - URI подключения к PostgreSQL
- `JWT_SECRET_KEY` - Секретный ключ для JWT
- `OPENSEARCH_USERNAME` - Имя пользователя OpenSearch
- `OPENSEARCH_PASSWORD` - Пароль OpenSearch
- `YANDEX_API_KEY` - API ключ Yandex GPT
- `YANDEX_FOLDER_ID` - Folder ID для Yandex GPT
- `OAUTH_CLIENT_ID` - Yandex OAuth Client ID
- `OAUTH_CLIENT_SECRET` - Yandex OAuth Client Secret

### 6.2. Файл конфигурации (config.yml)

```yaml
app:
  debug: true
  app_domain: 127.0.0.1
  db_uri: ${DB_URI}
  opensearch_host: 0.0.0.0
  opensearch_port: 9200
  opensearch_username: ${OPENSEARCH_USERNAME}
  opensearch_password: ${OPENSEARCH_PASSWORD}
  yandex_api_key: ${YANDEX_API_KEY}
  yandex_folder_id: ${YANDEX_FOLDER_ID}
  yandex_api_url: "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"
  rss_feeds:
    - "https://dev.to/feed"
    - "https://blog.cloudflare.com/rss/"
    - "https://vercel.com/changelog/feed"

jam:
  jwt:
    alg: HS256
    secret_key: ${JWT_SECRET_KEY}
    expire: 36000
  oauth2:
    providers:
      yandex:
        client_id: ${OAUTH_CLIENT_ID}
        client_secret: ${OAUTH_CLIENT_SECRET}
        redirect_url: ${OAUTH_REDIRECT_URL}
```

## 7. Развертывание

### 7.1. Docker Compose

Проект включает `docker-compose.yml` для локального развертывания:

- **backend** - Backend приложение (порт 8000)
- **postgres** - PostgreSQL база данных
- **opensearch** - OpenSearch (порты 9200, 9600)

### 7.2. Запуск

```bash
# Установка зависимостей
uv sync

# Запуск через Docker Compose
docker-compose up -d

# Или локально
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

### 7.3. Миграции

```bash
# Инициализация миграций
aerich init -t src.infra.config.aerich_config.TORTOISE_ORM

# Создание миграции
aerich migrate

# Применение миграций
aerich upgrade
```

## 8. API Документация

API документация доступна через OpenAPI/Swagger:

- **Swagger UI:** `http://localhost:8000/schema/swagger`
- **ReDoc:** `http://localhost:8000/schema/redoc`
- **OpenAPI JSON:** `http://localhost:8000/schema/openapi.json`

## 9. Тестирование

### 9.1. Структура тестов

- `tests/test_user_service_unit.py` - Unit тесты UserService
- `tests/test_user_service_integration.py` - Интеграционные тесты
- `tests/testproviders.py` - Тесты провайдеров
- `tests/testcontainer.py` - Тесты контейнера зависимостей

### 9.2. Запуск тестов

```bash
pytest tests/
```

## 10. Мониторинг и логирование

- Логирование через стандартный `logging` модуль Python
- Настройка логирования в `src/infra/config/logging.py`
- Логи включают информацию о RSS индексации, ошибках API, аутентификации

## 11. Будущие улучшения

- [ ] Кэширование популярных статей
- [ ] Rate limiting для API
- [ ] Метрики и мониторинг (Prometheus/Grafana)
- [ ] WebSocket для real-time обновлений
- [ ] Поддержка дополнительных OAuth провайдеров
- [ ] Расширенная аналитика чтения статей
- [ ] Рекомендательная система на основе ML
- [ ] Экспорт статей в различные форматы

## 12. Лицензия

[Указать лицензию проекта]

## 13. Контакты

[Контактная информация команды разработки]

