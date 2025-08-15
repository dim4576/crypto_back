# Резервное копирование и восстановление монет

## 🎯 Команды для работы с данными монет

В проекте добавлены две команды Django для экспорта и импорта данных о монетах:

### 📤 Экспорт монет: `export_coins`

Экспортирует все монеты из базы данных в JSON файл.

### 🗂️ Автоматическое резервное копирование: `backup_coins`

Создает резервную копию с автоматическим именем файла и управлением версиями.

#### Базовое использование:
```bash
python manage.py backup_coins
```
Создает файл в папке `backups/` с именем вида `coins_backup_20250815_232347.json`

#### Расширенные опции:
```bash
# Красивое форматирование JSON
python manage.py backup_coins --pretty

# Указать папку для резервных копий
python manage.py backup_coins --directory my_backups

# Хранить только 3 последние копии
python manage.py backup_coins --keep-count 3

# Комбинировать опции
python manage.py backup_coins --pretty --directory daily_backups --keep-count 7
```

#### Базовое использование:
```bash
python manage.py export_coins
```
Создает файл `backup.json` с данными всех монет.

#### Расширенные опции:
```bash
# Красивое форматирование JSON
python manage.py export_coins --pretty

# Включить метаданные (дата экспорта, количество монет)
python manage.py export_coins --include-metadata

# Указать имя выходного файла
python manage.py export_coins --output my_backup.json

# Комбинировать опции
python manage.py export_coins --pretty --include-metadata --output coins_backup.json
```

#### Структура экспортируемых данных:
```json
{
  "coins": [
    {
      "id": 8198,
      "coin_id": "just-buy-1-worth-of-this-coin",
      "symbol": "$1",
      "name": "just buy $1 worth of this coin",
      "price": 0.00415418,
      "vol": 1728696.40514318,
      "change": -12.92379179,
      "last_update": "2025-08-14T22:56:15.980643+00:00"
    }
  ],
  "metadata": {
    "export_date": "2025-08-15T23:21:02.677202",
    "total_coins": 10499,
    "database_engine": "django.db.backends.postgresql",
    "export_command": "python manage.py export_coins"
  }
}
```

### 📥 Импорт монет: `import_coins`

Импортирует монеты из JSON файла в базу данных.

#### Базовое использование:
```bash
python manage.py import_coins backup.json
```

#### Опции:
```bash
# Режим просмотра без импорта
python manage.py import_coins backup.json --dry-run

# Обновлять существующие монеты
python manage.py import_coins backup.json --update-existing

# Очистить все существующие монеты перед импортом
python manage.py import_coins backup.json --clear-existing

# Комбинировать опции
python manage.py import_coins backup.json --dry-run --update-existing
```

## 💡 Примеры использования

### 1. Создание резервной копии
```bash
# Создать красивый JSON с метаданными
python manage.py export_coins --pretty --include-metadata

# Результат: backup.json (2.65 MB для 10499 монет)

# Или использовать автоматическое резервное копирование
python manage.py backup_coins --pretty

# Результат: backups/coins_backup_20250815_232347.json
```

### 2. Проверка файла перед импортом
```bash
# Просмотреть данные без изменения базы
python manage.py import_coins backup.json --dry-run
```

### 3. Восстановление данных
```bash
# Импортировать все монеты (пропуская существующие)
python manage.py import_coins backup.json

# Или обновить существующие и добавить новые
python manage.py import_coins backup.json --update-existing
```

### 4. Полная замена данных
```bash
# Очистить базу и импортировать заново
python manage.py import_coins backup.json --clear-existing
```

## 🔍 Статистика экспорта

При экспорте показывается подробная статистика:

- 📊 Общее количество монет
- 💾 Размер файла
- 📈 Монеты с ценой, объемом, изменением цены
- 📋 Пример экспортированных данных

## ⚠️ Важные замечания

1. **Размер файла**: Для 10,000+ монет файл может быть 2-3 MB
2. **Формат дат**: Даты экспортируются в ISO 8601 формате
3. **Транзакции**: Импорт выполняется в транзакции для безопасности
4. **Валидация**: Проверяются обязательные поля (coin_id, symbol)
5. **Обработка ошибок**: Подробные сообщения об ошибках при импорте

## 🎉 Результат

Теперь у вас есть надежный способ:
- ✅ Создавать резервные копии всех монет
- ✅ Восстанавливать данные из резервных копий
- ✅ Переносить данные между разными базами
- ✅ Анализировать данные без изменения базы
- ✅ Автоматически управлять версиями резервных копий
- ✅ Организованно хранить резервные копии по папкам

## 🚀 Преимущества команды `backup_coins`

1. **Автоматические имена файлов** - не нужно придумывать имена
2. **Управление версиями** - автоматически удаляет старые копии
3. **Организация по папкам** - структурированное хранение
4. **Метаданные** - полная информация о каждой копии
5. **Безопасность** - транзакционное создание копий

Команды полностью интегрированы в Django и поддерживают все стандартные опции управления. 