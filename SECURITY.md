# Руководство по безопасности

## Переменные окружения

### Что нужно скрыть в .env:

1. **SECRET_KEY** - секретный ключ Django
2. **DB_PASSWORD** - пароль базы данных
3. **COINGECKO_API_KEY** - API ключ CoinGecko
4. **DEBUG** - режим отладки (False для продакшена)
5. **ALLOWED_HOSTS** - разрешенные хосты

### Создание .env файла:

1. Скопируйте `env_example.txt` в `.env`
2. Обновите все значения под ваши настройки
3. Убедитесь, что `.env` добавлен в `.gitignore`

### Пример .env файла:

```bash
# Django Settings
SECRET_KEY=django-insecure-your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database Settings
DB_ENGINE=django.db.backends.postgresql
DB_NAME=your_db_name
DB_USER=your_db_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432

# API Keys
COINGECKO_API_KEY=your_api_key_here

# JWT Settings
JWT_ACCESS_TOKEN_LIFETIME=60
JWT_REFRESH_TOKEN_LIFETIME=1440

# CORS Settings
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

## Рекомендации по безопасности:

### 1. Секретные ключи:
- Генерируйте новый SECRET_KEY для каждого окружения
- Используйте длинные случайные строки
- Никогда не коммитьте в репозиторий

### 2. База данных:
- Используйте сложные пароли
- Ограничьте доступ к базе данных
- Регулярно обновляйте пароли

### 3. API ключи:
- Храните в переменных окружения
- Регулярно ротируйте ключи
- Используйте минимально необходимые права

### 4. Продакшен:
- DEBUG = False
- Используйте HTTPS
- Настройте CORS только для нужных доменов
- Ограничьте ALLOWED_HOSTS

### 5. Мониторинг:
- Логируйте попытки доступа
- Мониторьте необычную активность
- Регулярно проверяйте логи

## Генерация SECRET_KEY:

```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

## Проверка безопасности:

```bash
# Проверка настроек Django
python manage.py check --deploy

# Проверка зависимостей на уязвимости
pip-audit

# Проверка кода на проблемы безопасности
bandit -r .
``` 