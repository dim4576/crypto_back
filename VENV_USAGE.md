# Использование виртуального окружения

## 🎯 Восстановленные файлы

В папке `venv/Scripts/` теперь есть все необходимые файлы:

- **`Activate.ps1`** - активация для PowerShell
- **`activate.bat`** - активация для командной строки Windows
- **`deactivate.bat`** - деактивация для командной строки Windows

## 🚀 Активация виртуального окружения

### PowerShell (рекомендуется)
```powershell
# Активировать
& "venv\Scripts\Activate.ps1"

# Деактивировать
deactivate
```

### Командная строка Windows
```cmd
# Активировать
venv\Scripts\activate.bat

# Деактивировать
deactivate
```

## ✨ Автоматическая загрузка переменных

При активации виртуального окружения автоматически загружаются все переменные из файла `.env`:

- `SECRET_KEY`
- `DB_ENGINE`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`
- `COINGECKO_API_KEY`
- `JWT_ACCESS_TOKEN_LIFETIME`, `JWT_REFRESH_TOKEN_LIFETIME`
- `CORS_ALLOWED_ORIGINS`
- `DEBUG`, `ALLOWED_HOSTS`

## 🔍 Проверка работы

После активации вы увидите:
- Промпт изменится на `(venv) PS C:\...`
- Переменные окружения будут загружены
- Python сможет их видеть через `os.getenv()`

## 🧹 Деактивация

При деактивации:
- Промпт вернется к исходному виду
- Все переменные из `.env` будут удалены
- `os.getenv()` будет возвращать `None`

## 💡 Пример использования

```powershell
# 1. Активируем виртуальное окружение
& "venv\Scripts\Activate.ps1"

# 2. Проверяем переменные
echo $env:SECRET_KEY
python -c "import os; print(os.getenv('DB_PASSWORD'))"

# 3. Запускаем Django
python manage.py runserver

# 4. Деактивируем (в новом терминале)
deactivate
```

## ⚠️ Важные замечания

1. **PowerShell Execution Policy**: Убедитесь, что выполнение скриптов разрешено:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

2. **Переменные загружаются только в текущий процесс** - при открытии нового терминала нужно активировать заново

3. **Файл `.env` должен быть в корне проекта** (рядом с папкой `venv`)

## 🎉 Результат

Теперь у вас есть полнофункциональное виртуальное окружение с автоматической загрузкой переменных из `.env` файла, как это было раньше! 