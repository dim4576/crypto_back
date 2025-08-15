# Настройки PostgreSQL для config/settings.py
# Замените секцию DATABASES в settings.py на следующую:

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'drf_db',
        'USER': 'postgres',
        'PASSWORD': 'password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# Инструкции по настройке PostgreSQL:
# 1. Установите PostgreSQL: https://www.postgresql.org/download/
# 2. Создайте базу данных:
#    - Подключитесь к PostgreSQL: psql -U postgres
#    - Создайте базу: CREATE DATABASE drf_db;
#    - Выйдите: \q
# 3. Обновите настройки в config/settings.py
# 4. Примените миграции: python manage.py migrate 