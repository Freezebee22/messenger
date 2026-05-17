# API Endpoints (Эндпоинты)

## Основные эндпоинты
| Метод | Путь | Описание |
|-------|------|----------|
| GET | `/` | Приветствие, ссылка на документацию |
| GET | `/health` | Проверка здоровья сервиса (status + version) |

## Auth (`/api/auth`)
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/auth/register` | Регистрация пользователя. Принимает: email, username, password. Возвращает UserResponse + JWT-токен |
| POST | `/api/auth/login` | Авторизация. Принимает: email, password. Возвращает Token (access_token, token_type) |

## Users (`/api/users`)
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/users/` | Создание пользователя. Проверяет уникальность email и username. Возвращает UserResponse |
| GET | `/api/users/{user_id}` | Получение пользователя по ID. Возвращает UserResponse или 404 |

## Messages (`/api/messages`)
| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/api/messages/` | Создание сообщения. Принимает: content, conversation_id, sender_id. Возвращает MessageResponse |
| GET | `/api/messages/` | Получение всех сообщений диалога. Параметр: conversation_id. Возвращает список MessageResponse |
| PUT | `/api/messages/{message_id}` | Редактирование сообщения. Принимает: content. Возвращает обновлённое MessageResponse |
| DELETE | `/api/messages/{message_id}` | Удаление сообщения. Возвращает 204 No Content |

## Модели данных (Pydantic-схемы)

### User
- UserCreate: email (EmailStr), username (str), password (str)
- UserResponse: id, email, username, is_active, avatar_url (опц.), created_at
- UserUpdate: username (опц.), avatar_url (опц.)

### Message
- MessageCreate: content, conversation_id, sender_id
- MessageResponse: id, content, conversation_id, sender_id, created_at, updated_at (опц.), is_read

### Conversation
- ConversationCreate: name (опц.), is_group, participant_ids (List[int])
- ConversationResponse: id, name, is_group, created_at, updated_at (опц.), participants (List[int])

## SQLAlchemy-модели
- User: id, email, username, hashed_password, is_active, avatar_url, created_at
- Conversation: id, name, is_group, created_at, updated_at
- ConversationParticipant: связь многие-ко-многим
- Message: id, content, conversation_id, sender_id, created_at, updated_at, is_read

## Безопасность
- JWT-аутентификация (python-jose, HS256)
- Хеширование паролей (bcrypt, passlib)
- Валидация через Pydantic
- CORS настроен на * (можно ограничить через .env)
