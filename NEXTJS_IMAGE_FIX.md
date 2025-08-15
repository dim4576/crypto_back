# Исправление ошибки Next.js Image с localhost:8000

## Проблема
```
Runtime Error: Invalid src prop (http://localhost:8000/media/avatars/avatar.jpg) on `next/image`, 
hostname "localhost" is not configured under `images` in your `next.config.js`
```

## Решение

### Вариант 1: Использовать `next.config.js` (рекомендуется)

1. **Переименуйте** `next.config.simple.js` в `next.config.js`
2. **Удалите** старый `next.config.js` если он существует
3. **Перезапустите** Next.js сервер

```bash
# Переименовать файл
mv next.config.simple.js next.config.js

# Перезапустить сервер
npm run dev
# или
yarn dev
```

### Вариант 2: Использовать TypeScript конфигурацию

Если ваш проект использует TypeScript:
1. **Переименуйте** `next.config.ts` в `next.config.js`
2. **Удалите** другие конфигурационные файлы
3. **Перезапустите** сервер

### Вариант 3: Ручное создание конфигурации

Создайте файл `next.config.js` в корне проекта:

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    domains: ['localhost'],
  },
}

module.exports = nextConfig
```

## Проверка решения

После применения конфигурации:

1. **Перезапустите** Next.js сервер
2. **Обновите** страницу в браузере
3. **Проверьте**, что аватары загружаются без ошибок

## Структура файлов

```
your-project/
├── next.config.js          ← Основной файл конфигурации
├── next.config.ts          ← TypeScript версия (если нужно)
├── next.config.simple.js   ← Упрощенная версия
└── src/
    └── components/
        └── Avatar.tsx      ← Компонент с ошибкой
```

## Дополнительные настройки

### Для продакшена
```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    domains: process.env.NODE_ENV === 'development' 
      ? ['localhost'] 
      : ['yourdomain.com'],
  },
}

module.exports = nextConfig
```

### Расширенная конфигурация
```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    remotePatterns: [
      {
        protocol: 'http',
        hostname: 'localhost',
        port: '8000',
        pathname: '/media/**',
      },
    ],
  },
}

module.exports = nextConfig
```

## Устранение неполадок

### Ошибка все еще появляется?
1. ✅ Проверьте, что файл `next.config.js` находится в корне проекта
2. ✅ Убедитесь, что сервер перезапущен
3. ✅ Проверьте синтаксис JavaScript в конфигурации
4. ✅ Очистите кэш браузера

### Проверка конфигурации
```bash
# Проверить, что файл существует
ls -la next.config.js

# Проверить содержимое
cat next.config.js

# Проверить синтаксис
node -c next.config.js
```

## Результат

После правильной настройки:
- ✅ Аватары загружаются с `localhost:8000`
- ✅ Ошибка Runtime Error исчезает
- ✅ Компонент `Avatar` работает корректно
- ✅ Изображения отображаются в Next.js приложении

## Важно!

- **Всегда перезапускайте** Next.js сервер после изменения конфигурации
- **Используйте только один** файл конфигурации
- **Проверяйте синтаксис** JavaScript/TypeScript
- **Для продакшена** настройте правильные домены 