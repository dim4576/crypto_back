# Настройка аватаров в Django REST Framework

## Описание

В проекте настроена система аватаров для профилей пользователей. Аватары хранятся в поле `avatar` модели `Profile` и отдаются через Django медиа файлы, а также в формате base64 для удобства использования в API.

## Структура

### Модель Profile
```python
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
```

### Настройки медиа файлов
В `config/settings.py` добавлены:
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```

### URL для медиа файлов
В `config/urls.py` добавлены:
```python
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

## Как это работает

1. **Загрузка аватара**: При создании/обновлении профиля, аватар сохраняется в директорию `media/avatars/`
2. **URL аватара**: Django автоматически генерирует URL вида `/media/avatars/filename.jpg`
3. **Base64 аватар**: Сериализатор автоматически конвертирует изображение в base64 формат
4. **Доступ к аватару**: Файл доступен по прямому URL через веб-сервер

## API Endpoints

### Получение профиля с аватаром
```
GET /api/profiles/{id}/
```

Ответ включает оба поля для аватара:
```json
{
    "id": 1,
    "user": {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "first_name": "",
        "last_name": ""
    },
    "bio": "",
    "birth_date": null,
    "avatar": "avatars/IMG20250628195811.jpg",
    "avatar_base64": "data:image/jpeg;base64,/9j/4QVIRXhpZgAATU0AKgAAAAg..."
}
```

### Поля аватара

- **`avatar`**: Относительный путь к файлу аватара (например: `avatars/filename.jpg`)
- **`avatar_base64`**: Base64 представление изображения в формате data URL (например: `data:image/jpeg;base64,...`)

### Прямой доступ к аватару
```
GET /media/avatars/filename.jpg
```

## Преимущества base64 аватаров

1. **Один запрос**: Получаете изображение вместе с данными профиля
2. **Нет CORS проблем**: Изображение встроено в JSON ответ
3. **Кэширование**: Можно кэшировать весь ответ целиком
4. **Простота**: Не нужно делать дополнительные HTTP запросы для изображений

## Тестирование

### 1. Запуск сервера
```bash
python manage.py runserver
```

### 2. Проверка аватара в браузере
Откройте: `http://localhost:8000/media/avatars/IMG20250628195811.jpg`

### 3. Проверка API профиля
Откройте: `http://localhost:8000/api/profiles/1/`

### 4. Тест base64 аватаров
```bash
python test_base64_avatar.py
```

### 5. Тест HTTP API
```bash
python test_http_api.py
```

## Загрузка нового аватара

### Через Django Admin
1. Откройте `/admin/`
2. Перейдите в раздел Profiles
3. Выберите профиль и загрузите новый аватар

### Через API
```bash
curl -X PUT \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "avatar=@new_avatar.jpg" \
  http://localhost:8000/api/profiles/me/
```

## Структура директорий

```
drf_project/
├── media/                    # Медиа файлы (создается автоматически)
│   └── avatars/            # Аватары пользователей
│       ├── IMG20250628195811.jpg
│       └── myMarryPhoto.JPG
├── avatars/                 # Исходные аватары (для копирования)
└── ...
```

## Технические детали

### Сериализатор ProfileSerializer
```python
class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    avatar_base64 = serializers.SerializerMethodField()
    
    class Meta:
        model = Profile
        fields = ('id', 'user', 'bio', 'birth_date', 'avatar', 'avatar_base64')
    
    def get_avatar_base64(self, obj):
        """Возвращает аватар в формате base64"""
        if obj.avatar:
            try:
                with open(obj.avatar.path, 'rb') as image_file:
                    encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                    mime_type = self._get_mime_type(obj.avatar.name)
                    return f"data:{mime_type};base64,{encoded_string}"
            except Exception:
                return None
        return None
```

### Поддерживаемые форматы
- JPEG (.jpg, .jpeg)
- PNG (.png)
- GIF (.gif)
- BMP (.bmp)
- WebP (.webp)

## Важные моменты

1. **Размер файлов**: Base64 увеличивает размер ответа примерно на 33%
2. **Производительность**: Для больших изображений рекомендуется использовать обычные URL
3. **Кэширование**: Base64 ответы можно кэшировать целиком
4. **Безопасность**: В продакшене настройте правильные права доступа к медиа файлам

## Устранение неполадок

### Аватар не отображается
1. Проверьте, что файл существует в `media/avatars/`
2. Убедитесь, что `MEDIA_URL` и `MEDIA_ROOT` настроены правильно
3. Проверьте права доступа к файлам

### Base64 аватар не генерируется
1. Проверьте, что файл существует и доступен для чтения
2. Убедитесь, что сериализатор правильно настроен
3. Проверьте логи Django на наличие ошибок

### Ошибка 404 для медиа файлов
1. Убедитесь, что URL для медиа файлов добавлен в `urls.py`
2. Проверьте, что `DEBUG = True` в настройках
3. В продакшене настройте веб-сервер (nginx, Apache) для раздачи медиа файлов 