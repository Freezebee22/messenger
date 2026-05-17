# Messenger API

## Обзор проекта
Messenger API – это RESTful сервис, реализующий базовые функции обмена сообщениями, аутентификации и управления пользователями. Проект построен на современном стеке технологий Python и предназначен для развертывания в контейнерах Docker.

## Цель проекта
- Предоставить масштабируемый backend для мессенджерного приложения.  
- Обеспечить простую интеграцию с фронтендом через REST API.  
- Поддержать хранение истории диалогов в PostgreSQL.  
- Реализовать JWT‑аутентификацию и авторизацию.  
- Упростить развертывание с помощью Docker‑Compose.

## Используемый стек технологий
| Категория | Технология |
|-----------|------------|
| Язык | Python 3.11 |
| Web‑фреймворк | FastAPI |
| Асинхронность | asyncio / Starlette |
| База данных | PostgreSQL (SQLAlchemy ORM) |
| Миграции | Alembic |
| Аутентификация | JWT (python‑jose, passlib) |
| Конфигурация | Pydantic Settings (dotenv) |
| Контейнеризация | Docker, Docker‑Compose |
| Тестирование/Линтинг | (не указано, но проект готов к добавлению) |

## Структура проекта
```
backend/
├── app/
│   ├── api/                # роутеры (users, auth, messages)
│   ├── core/               # конфигурация и подключение к БД
│   │   ├── config.py
│   │   └── database.py
│   ├── models/             # SQLAlchemy модели
│   │   ├── conversation.py
│   │   ├── conversation_participant.py
│   │   ├── message.py
│   │   └── user.py
│   ├── schemas/            # Pydantic схемами (валидация/сериализация)
│   │   ├── conversation.py
│   │   ├── message.py
│   │   └── user.py
│   └── services/           # бизнес‑логика (user_service.py)
├── alembic/                # миграции
├── .env.example            # шаблон переменных окружения
├── .env                    # фактические переменные (не в репозитории)
├── Dockerfile
├── entrypoint.sh
├── requirements.txt
└── alembic.ini
```
- **app/main.py** – точка входа, инициализация FastAPI, подключение middleware, роутеров и health‑эндпоинта.  
- **app/api/** – отдельные роутеры для разных функциональных областей.  
- **app/core/** – централизованная конфигурация и работа с БД.  
- **app/models/** – ORM‑модели, описывающие таблицы PostgreSQL.  
- **app/schemas/** – схемы валидации запросов/ответов.  
- **app/services/** – бизнес‑логика (например, `user_service.py`).  
- **alembic/** – скрипты миграций.  
- **Dockerfile** – собирает образ Python‑приложения, копирует код и устанавливает зависимости.  
- **docker-compose.yml** – оркестрация контейнеров (backend + PostgreSQL).  
- **entrypoint.sh** – скрипт, запускающий миграции и затем стартующий uvicorn.

## Как использовать

### 1. Клонирование репозитория
```bash
git clone <repo-url>
cd messenger/backend
```

### 2. Настройка окружения
Скопируйте `.env.example` в `.env` и укажите нужные значения:
```env
DB_USER=meowssenger
DB_PASSWORD=meowssenger777
DB_NAME=messenger_db
SECRET_KEY=your_secret_key
JWT_SECRET=your_jwt_secret
```

### 3. Сборка и запуск контейнеров
```bash
docker-compose up --build -d
```
Контейнеры:
- `messenger_db` – PostgreSQL.  
- `messenger_backend` – FastAPI‑приложение.

### 4. Выполнение миграций
`entrypoint.sh` автоматически запускает `alembic upgrade head` при старте контейнера. При необходимости можно выполнить вручную:
```bash
docker-compose exec backend alembic upgrade head
```

### 5. Доступ к API
После запуска сервис будет доступен по адресу:
```
http://localhost:8000
```
Документация OpenAPI доступна по:
```
http://localhost:8000/docs
```
Redoc – по:
```
http://localhost:8000/redoc
```

### 6. Тестовые запросы
- **Health‑check**: `GET /health` → `{"status":"ok","version":"1.0.0"}`  
- **Регистрация/логин** – эндпоинты `/api/auth/register`, `/api/auth/login`.  
- **Управление пользователями** – `/api/users/...`.  
- **Работа с сообщениями** – `/api/messages/...`.

## Цель использования в курсовой
Данный проект демонстрирует:
- Архитектуру микросервисов с FastAPI.  
- Интеграцию асинхронного API с реляционной БД.  
- Практики контейнеризации и CI/CD через Docker‑Compose.  
- Принципы построения RESTful API с аутентификацией JWT.  
- Структурирование кода согласно лучшим практикам (разделение на роутеры, сервисы, модели, схемы).

Эти аспекты делают проект подходящим примером для анализа в курсовой работе по теме «Современные веб‑приложения на Python».