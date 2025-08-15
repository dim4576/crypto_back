# DRF Project с JWT и Swagger

Базовый проект Django REST Framework с JWT аутентификацией, Swagger документацией и PostgreSQL базой данных.

## Установка

1. Клонируйте репозиторий
2. Создайте виртуальное окружение:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Настройте базу данных PostgreSQL:
   - Создайте базу данных `drf_db`
   - Обновите настройки в `config/settings.py` или используйте переменные окружения

5. Примените миграции:
```bash
python manage.py migrate
```

6. Создайте суперпользователя:
```bash
python manage.py createsuperuser
```

7. Настройте переменные окружения:
   - Скопируйте файл `env_example.txt` в `.env`
   - Обновите значения в файле `.env` под ваши настройки
   - **ВАЖНО**: Никогда не коммитьте файл `.env` в репозиторий!

8. Запустите сервер:
```bash
python manage.py runserver
```

## API Endpoints

### 🔐 Аутентификация и авторизация

API использует JWT (JSON Web Tokens) для аутентификации:
- **Access Token**: короткий срок жизни (60 минут)
- **Refresh Token**: длительный срок жизни (1 день)

#### Endpoints для аутентификации:

**1. Регистрация пользователя**
```
POST /api/auth/register/
```
**Параметры:**
```json
{
    "username": "newuser",
    "email": "user@example.com",
    "password": "password123",
    "first_name": "Иван",
    "last_name": "Иванов"
}
```
**Ответ:**
```json
{
    "user": {
        "id": 1,
        "username": "newuser",
        "email": "user@example.com",
        "first_name": "Иван",
        "last_name": "Иванов"
    },
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**2. Вход в систему**
```
POST /api/auth/login/
```
**Параметры:**
```json
{
    "username": "admin",
    "password": "admin123"
}
```

**3. Обновление токена**
```
POST /api/token/refresh/
```
**Параметры:**
```json
{
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 👥 Управление пользователями

**Базовый URL:** `/api/users/`

#### Endpoints:
- `GET /api/users/` - Список всех пользователей (требует аутентификации)
- `GET /api/users/{id}/` - Детали пользователя
- `PUT /api/users/{id}/` - Обновление пользователя (только свой профиль или админ)
- `PATCH /api/users/{id}/` - Частичное обновление пользователя
- `DELETE /api/users/{id}/` - Удаление пользователя (только свой профиль или админ)
- `GET /api/users/me/` - Информация о текущем пользователе
- `PUT /api/users/me/` - Обновление своего профиля
- `PATCH /api/users/me/` - Частичное обновление своего профиля
- `POST /api/users/change_password/` - Изменение пароля текущего пользователя
- `POST /api/users/{id}/update_user/` - Обновление пользователя (только для админов)
- `POST /api/users/{id}/delete_user/` - Удаление пользователя (только для админов)
- `POST /api/users/{id}/reset_password/` - Сброс пароля пользователя (только для админов)

**Пример ответа:**
```json
{
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "first_name": "Admin",
    "last_name": "User"
}
```

**Обновление профиля:**
```json
PUT /api/users/me/
{
    "first_name": "Новое имя",
    "last_name": "Новая фамилия",
    "email": "newemail@example.com"
}
```

**Изменение пароля:**
```json
POST /api/users/change_password/
{
    "current_password": "старый_пароль",
    "new_password": "новый_пароль",
    "confirm_password": "новый_пароль"
}
```

**Обновление пользователя (админ):**
```json
PUT /api/users/2/
{
    "username": "newusername",
    "email": "newemail@example.com",
    "first_name": "Имя",
    "last_name": "Фамилия"
}
```

**Сброс пароля (админ):**
```json
POST /api/users/2/reset_password/
```

**Ответ:**
```json
{
    "message": "Пароль для пользователя username сброшен",
    "new_password": "aB3xK9mN2pQ7"
}
```

### 🎭 Управление профилями

**Базовый URL:** `/api/profiles/`

#### Endpoints:
- `GET /api/profiles/` - Список всех профилей
- `GET /api/profiles/{id}/` - Детали профиля
- `POST /api/profiles/` - Создание профиля
- `PUT /api/profiles/{id}/` - Обновление профиля
- `PATCH /api/profiles/{id}/` - Частичное обновление
- `DELETE /api/profiles/{id}/` - Удаление профиля
- `GET /api/profiles/me/` - Профиль текущего пользователя
- `PUT /api/profiles/me/` - Обновление своего профиля
- `PATCH /api/profiles/me/` - Частичное обновление своего профиля

**Структура профиля:**
```json
{
    "id": 1,
    "user": {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "first_name": "Admin",
        "last_name": "User"
    },
    "bio": "О себе...",
    "birth_date": "1990-01-01",
    "avatar": "/media/avatars/avatar.jpg"
}
```

### 📝 Управление постами

**Базовый URL:** `/api/posts/`

#### Endpoints:
- `GET /api/posts/` - Список всех постов
- `GET /api/posts/{id}/` - Детали поста
- `POST /api/posts/` - Создание поста
- `PUT /api/posts/{id}/` - Обновление поста
- `PATCH /api/posts/{id}/` - Частичное обновление
- `DELETE /api/posts/{id}/` - Удаление поста
- `GET /api/posts/my_posts/` - Посты текущего пользователя

**Структура поста:**
```json
{
    "id": 1,
    "author": {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "first_name": "Admin",
        "last_name": "User"
    },
    "title": "Заголовок поста",
    "content": "Содержание поста...",
    "created_at": "2024-01-01T12:00:00Z",
    "updated_at": "2024-01-01T12:00:00Z",
    "is_published": true
}
```

### 🪙 Управление монетами (Cryptocurrency API)

**Базовый URL:** `/api/coins/`

API для работы с данными о криптовалютах, включая цены, объемы торгов и изменения курса. **Использует реальный API CoinGecko для получения актуальных данных.**

#### Источник данных:
- **API CoinGecko** - официальный API для криптовалютных данных
- **Автоматическое обновление** - данные обновляются в реальном времени
- **Пакетная обработка** - оптимизированная работа с большими объемами данных
- **Обработка ошибок** - автоматические повторные попытки при сбоях API

#### Модель данных:
```json
{
    "id": 1,
    "coin_id": "bitcoin",
    "symbol": "BTC",
    "name": "Bitcoin",
    "price": "45000.00",
    "vol": "25000000000.00",
    "change": "2.5",
    "last_update": "2025-08-12T01:00:00Z"
}
```

#### Endpoints:

**1. Список монет с пагинацией и фильтрацией**
```
GET /api/coins/
```

**Параметры запроса:**
- `page` (int, по умолчанию: 1) - Номер страницы
- `page_size` (int, по умолчанию: 50) - Размер страницы
- `search` (string) - Поиск по символу, названию или coin_id
- `symbol` (string) - Фильтр по символу
- `min_price` (decimal) - Минимальная цена
- `max_price` (decimal) - Максимальная цена
- `sort_by` (string, по умолчанию: 'symbol') - Поле для сортировки
- `sort_order` (string, по умолчанию: 'asc') - Порядок сортировки ('asc' или 'desc')

**Примеры запросов:**
```bash
# Базовый список
GET /api/coins/

# С пагинацией
GET /api/coins/?page=2&page_size=20

# Поиск по названию
GET /api/coins/?search=bitcoin

# Фильтр по цене
GET /api/coins/?min_price=1000&max_price=50000

# Сортировка по цене по убыванию
GET /api/coins/?sort_by=price&sort_order=desc

# Комбинированный запрос
GET /api/coins/?search=eth&min_price=100&sort_by=price&sort_order=desc&page=1&page_size=10
```

**Ответ:**
```json
{
    "success": true,
    "data": [
        {
            "id": 1,
            "coin_id": "bitcoin",
            "symbol": "BTC",
            "name": "Bitcoin",
            "price": "45000.00",
            "vol": "25000000000.00",
            "change": "2.5",
            "last_update": "2025-08-12T01:00:00Z"
        }
    ],
    "pagination": {
        "page": 1,
        "page_size": 50,
        "total_pages": 10,
        "total_count": 500,
        "has_next": true,
        "has_previous": false
    }
}
```

**2. Детали конкретной монеты**
```
GET /api/coins/{coin_id}/
```

**Параметры:**
- `coin_id` (string) - Уникальный идентификатор монеты или числовой ID

**Примеры:**
```bash
# По coin_id
GET /api/coins/bitcoin/

# По числовому ID
GET /api/coins/1/
```

**Ответ:**
```json
{
    "success": true,
    "data": {
        "id": 1,
        "coin_id": "bitcoin",
        "symbol": "BTC",
        "name": "Bitcoin",
        "price": "45000.00",
        "vol": "25000000000.00",
        "change": "2.5",
        "last_update": "2025-08-12T01:00:00Z"
    }
}
```

**3. Статистика по монетам**
```
GET /api/coins/statistics/
```

**Ответ:**
```json
{
    "success": true,
    "data": {
        "total_coins": 500,
        "price_statistics": {
            "with_price": 450,
            "without_price": 50,
            "percentage_with_price": 90.0
        },
        "volume_statistics": {
            "with_volume": 400,
            "without_volume": 100,
            "percentage_with_volume": 80.0
        },
        "change_statistics": {
            "with_change": 380,
            "without_change": 120,
            "percentage_with_change": 76.0
        },
        "top_by_price": [
            {
                "symbol": "BTC",
                "name": "Bitcoin",
                "price": 45000.00
            }
        ],
        "top_by_volume": [
            {
                "symbol": "ETH",
                "name": "Ethereum",
                "vol": 15000000000.00
            }
        ],
        "top_by_change": [
            {
                "symbol": "DOGE",
                "name": "Dogecoin",
                "change": 15.5
            }
        ]
    }
}
```

**4. Поиск монет**
```
GET /api/coins/search/?q={query}
```

**Параметры:**
- `q` (string, обязательный) - Поисковый запрос

**Примеры:**
```bash
# Поиск по символу
GET /api/coins/search/?q=btc

# Поиск по названию
GET /api/coins/search/?q=bitcoin

# Поиск по coin_id
GET /api/coins/search/?q=ethereum
```

**Ответ:**
```json
{
    "success": true,
    "data": [
        {
            "id": 1,
            "coin_id": "bitcoin",
            "symbol": "BTC",
            "name": "Bitcoin",
            "price": "45000.00",
            "vol": "25000000000.00",
            "change": "2.5",
            "last_update": "2025-08-12T01:00:00Z"
        }
    ],
    "query": "btc",
    "count": 1
}
```

**5. Массовое обновление данных**
```
POST /api/coins/bulk_update/
```

**Параметры:**
```json
[
    {
        "coin_id": "bitcoin",
        "symbol": "BTC",
        "name": "Bitcoin",
        "price": "45000.00",
        "vol": "25000000000.00",
        "change": "2.5"
    },
    {
        "coin_id": "ethereum",
        "symbol": "ETH",
        "name": "Ethereum",
        "price": "3000.00",
        "vol": "15000000000.00",
        "change": "-1.2"
    }
]
```

**Ответ:**
```json
{
    "success": true,
    "updated_count": 2,
    "errors": [],
    "total_processed": 2
}
```

**6. Проверка здоровья данных**
```
GET /api/coins/health/
```

**Ответ:**
```json
{
    "success": true,
    "data": {
        "status": "healthy",
        "total_coins": 500,
        "coins_with_all_data": 380,
        "quality_percentage": 76.0,
        "latest_update": "2025-08-12T01:00:00Z",
        "timestamp": "2025-08-12T01:00:00Z"
    }
}
```

**7. Запуск обновления всех монет**
```
POST /api/coins/update_all/
```

**Ответ:**
```json
{
    "success": true,
    "task_id": "550e8400-e29b-41d4-a716-446655440000",
    "message": "Обновление всех монет запущено",
    "status": "started"
}
```

**8. Получение прогресса обновления**
```
GET /api/coins/update_progress/?task_id={task_id}
```

**Параметры:**
- `task_id` (string, обязательный) - ID задачи обновления

**Ответ:**
```json
{
    "success": true,
    "data": {
        "task_id": "550e8400-e29b-41d4-a716-446655440000",
        "status": "running",
        "progress_percentage": 45.5,
        "total_coins": 500,
        "processed_coins": 228,
        "updated_coins": 225,
        "failed_coins": 3,
        "start_time": "2025-08-12T02:00:00Z",
        "estimated_completion": null,
        "current_coin": "ETH",
        "errors": [
            "Ошибка обновления BTC: Connection timeout",
            "Ошибка обновления DOGE: Invalid response"
        ],
        "last_update": "2025-08-12T02:15:30Z"
    }
}
```

**9. Получение статуса конкретной монеты**
```
GET /api/coins/update_status/?coin_id={coin_id}
```

**Параметры:**
- `coin_id` (string, обязательный) - ID монеты

**Ответ:**
```json
{
    "success": true,
    "data": {
        "coin_id": "bitcoin",
        "symbol": "BTC",
        "name": "Bitcoin",
        "status": "active",
        "last_update_attempt": "2025-08-12T02:00:00Z",
        "last_successful_update": "2025-08-12T02:00:00Z",
        "update_frequency": "high",
        "next_update": "2025-08-12T03:00:00Z",
        "error_count": 0,
        "last_error": "",
        "data_quality": "excellent"
    }
}
```

**10. Обновление конкретных монет**
```
POST /api/coins/update_specific/
```

**Параметры:**
```json
{
    "coin_ids": ["bitcoin", "ethereum", "dogecoin"],
    "update_type": "all",
    "priority": "high",
    "force_update": false
}
```

**Параметры:**
- `coin_ids` (array) - Список ID монет для обновления
- `update_type` (string) - Тип обновления: 'price', 'volume', 'change', 'all'
- `priority` (string) - Приоритет: 'low', 'normal', 'high', 'urgent'
- `force_update` (boolean) - Принудительное обновление

**Ответ:**
```json
{
    "success": true,
    "task_id": "550e8400-e29b-41d4-a716-446655440001",
    "message": "Обновление 3 монет запущено",
    "status": "started",
    "update_type": "all",
    "priority": "high"
}
```

**11. Список активных задач**
```
GET /api/coins/active_tasks/
```

**Ответ:**
```json
{
    "success": true,
    "data": {
        "active_tasks_count": 2,
        "tasks": [
            {
                "task_id": "550e8400-e29b-41d4-a716-446655440000",
                "status": "running",
                "progress_percentage": 45.5,
                "total_coins": 500,
                "processed_coins": 228,
                "start_time": "2025-08-12T02:00:00Z",
                "current_coin": "ETH"
            },
            {
                "task_id": "550e8400-e29b-41d4-a716-446655440001",
                "status": "running",
                "progress_percentage": 66.7,
                "total_coins": 3,
                "processed_coins": 2,
                "start_time": "2025-08-12T02:10:00Z",
                "current_coin": "DOGE"
            }
        ]
    }
}
```

**12. Отмена задачи**
```
POST /api/coins/cancel_task/
```

**Параметры:**
```json
{
    "task_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Ответ:**
```json
{
    "success": true,
    "message": "Задача отменена",
    "task_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Статусы здоровья:**
- `healthy` - Качество данных ≥ 80%
- `warning` - Качество данных 60-79%
- `critical` - Качество данных < 60%

**Статусы задач:**
- `pending` - Задача ожидает выполнения
- `running` - Задача выполняется
- `completed` - Задача завершена успешно
- `failed` - Задача завершена с ошибкой
- `cancelled` - Задача отменена

**Качество данных:**
- `excellent` - Все поля заполнены (цена, объем, изменение)
- `good` - Заполнены 2 из 3 полей
- `poor` - Заполнено менее 2 полей

**Частота обновления:**
- `high` - Обновление менее часа назад
- `medium` - Обновление от 1 часа до 1 дня назад
- `low` - Обновление более 1 дня назад

#### Примеры использования API монет:

**1. Получение топ-10 монет по цене:**
```bash
curl -X GET "http://localhost:8000/api/coins/?sort_by=price&sort_order=desc&page_size=10"
```

**2. Поиск монет по ключевому слову:**
```bash
curl -X GET "http://localhost:8000/api/coins/search/?q=bitcoin"
```

**3. Фильтрация монет по диапазону цен:**
```bash
curl -X GET "http://localhost:8000/api/coins/?min_price=100&max_price=1000"
```

**4. Получение статистики:**
```bash
curl -X GET "http://localhost:8000/api/coins/statistics/"
```

**5. Проверка здоровья данных:**
```bash
curl -X GET "http://localhost:8000/api/coins/health/"
```

**6. Массовое обновление:**
```bash
curl -X POST "http://localhost:8000/api/coins/bulk_update/" \
  -H "Content-Type: application/json" \
  -d '[
    {
        "coin_id": "test-coin",
        "symbol": "TEST",
        "name": "Test Coin",
        "price": "1.00",
        "vol": "1000.00",
        "change": "0.0"
    }
]'
```

**7. Запуск обновления всех монет:**
```bash
curl -X POST "http://localhost:8000/api/coins/update_all/"
```

**8. Отслеживание прогресса обновления:**
```bash
curl -X GET "http://localhost:8000/api/coins/update_progress/?task_id=YOUR_TASK_ID"
```

**9. Получение статуса конкретной монеты:**
```bash
curl -X GET "http://localhost:8000/api/coins/update_status/?coin_id=bitcoin"
```

**10. Обновление конкретных монет:**
```bash
curl -X POST "http://localhost:8000/api/coins/update_specific/" \
  -H "Content-Type: application/json" \
  -d '{
    "coin_ids": ["bitcoin", "ethereum"],
    "update_type": "all",
    "priority": "high",
    "force_update": false
  }'
```

**11. Просмотр активных задач:**
```bash
curl -X GET "http://localhost:8000/api/coins/active_tasks/"
```

**12. Отмена задачи:**
```bash
curl -X POST "http://localhost:8000/api/coins/cancel_task/" \
  -H "Content-Type: application/json" \
  -d '{"task_id": "YOUR_TASK_ID"}'
```

#### Особенности API монет:

- **Автоматическая пагинация** для больших списков
- **Гибкая фильтрация** по различным критериям
- **Сортировка** по любому полю
- **Поиск** по символу, названию и coin_id
- **Валидация данных** через DRF сериализаторы
- **Обработка ошибок** с подробными сообщениями
- **Поддержка bulk операций** для массовых обновлений
- **Мониторинг качества данных** через health check
- **Асинхронное обновление** всех монет с отслеживанием прогресса
- **Управление задачами** с возможностью отмены и мониторинга
- **Приоритизация обновлений** для конкретных монет
- **Детальная статистика** по каждой монете и процессу обновления
- **Реальные данные** от API CoinGecko в реальном времени
- **Пакетная обработка** для оптимизации работы с большими объемами
- **Автоматические повторные попытки** при сбоях API

### 🏥 Системные endpoints

**Health Check:**
```
GET /api/health/
```
**Ответ:**
```json
{
    "status": "healthy",
    "timestamp": "2025-08-07T21:04:38.475792+00:00",
    "version": "1.0.0",
    "database": {
        "status": "healthy",
        "connection": "sqlite"
    },
    "statistics": {
        "users": 3,
        "profiles": 3,
        "posts": 2,
        "published_posts": 1
    },
    "services": {
        "api": "healthy",
        "authentication": "healthy",
        "database": "healthy"
    }
}
```

## 🔧 Использование API

### 1. Получение токена доступа:
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

### 2. Использование токена:
```bash
curl -X GET http://localhost:8000/api/users/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 3. Создание поста:
```bash
curl -X POST http://localhost:8000/api/posts/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Новый пост", "content": "Содержание", "is_published": true}'
```

### 4. Проверка состояния API:
```bash
curl -X GET http://localhost:8000/api/health/
```

### 5. Обновление профиля пользователя:
```bash
curl -X PUT http://localhost:8000/api/users/me/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Новое имя", "last_name": "Новая фамилия"}'
```

### 6. Изменение пароля:
```bash
curl -X POST http://localhost:8000/api/users/change_password/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "current_password": "старый_пароль",
    "new_password": "новый_пароль",
    "confirm_password": "новый_пароль"
  }'
```

### 7. Обновление пользователя (админ):
```bash
curl -X PUT http://localhost:8000/api/users/2/ \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"username": "newusername", "email": "newemail@example.com"}'
```

### 8. Сброс пароля пользователя (админ):
```bash
curl -X POST http://localhost:8000/api/users/2/reset_password/ \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN"
```

## 🛡️ Безопасность

- Все endpoints (кроме аутентификации) требуют JWT токен
- Пароли хешируются при создании пользователей
- Автоматическое создание профиля при регистрации
- Авторы могут управлять только своими постами

## 📄 Пагинация

API поддерживает пагинацию:
- Размер страницы: 10 элементов
- Параметр: `?page=1`

## Документация API

- Swagger UI: http://localhost:8000/swagger/
- ReDoc: http://localhost:8000/redoc/

## Использование JWT

1. Получите токен через `/api/auth/login/` или `/api/auth/register/`
2. Используйте токен в заголовке: `Authorization: Bearer <your_token>`
3. Обновите токен через `/api/token/refresh/`

## Настройка PostgreSQL

Для использования PostgreSQL настройте переменные окружения в файле `.env`:

```bash
DB_ENGINE=django.db.backends.postgresql
DB_NAME=drf_db
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_HOST=localhost
DB_PORT=5432
```

Или используйте переменную `DATABASE_URL`:

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/drf_db
```

**Примечание:** Настройки базы данных теперь автоматически загружаются из переменных окружения.

## Переменные окружения

Создайте файл `.env` в корне проекта на основе `env_example.txt`:

### Основные настройки Django:
```
# Django Settings
SECRET_KEY=django-insecure-your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Настройки базы данных:
```
# Database Settings
DB_ENGINE=django.db.backends.postgresql
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your_db_password_here
DB_HOST=localhost
DB_PORT=5432
```

### API ключи:
```
# CoinGecko API Settings
COINGECKO_API_KEY=your_api_key_here
```

### Настройки JWT:
```
# JWT Settings
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440
```

### Настройки CORS:
```
# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

**⚠️ ВАЖНО:**
- Никогда не коммитьте файл `.env` в репозиторий
- Добавьте `.env` в `.gitignore`
- Используйте разные значения для разработки и продакшена
- Регулярно обновляйте SECRET_KEY и API ключи

📖 **Подробнее о безопасности:** См. файл [SECURITY.md](SECURITY.md)