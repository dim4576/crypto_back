#!/usr/bin/env python3
"""
Скрипт для запуска Django с предварительной загрузкой переменных из .env
"""
import os
import sys
import subprocess

def load_env_file(file_path='.env'):
    """Загружает переменные из .env файла в os.environ"""
    if not os.path.exists(file_path):
        print(f"❌ Файл {file_path} не найден!")
        return False
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Пропускаем комментарии и пустые строки
                if line.startswith('#') or not line:
                    continue
                
                # Разбираем строку на ключ и значение
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    # Убираем кавычки если есть
                    if value.startswith('"') and value.endswith('"'):
                        value = value[1:-1]
                    elif value.startswith("'") and value.endswith("'"):
                        value = value[1:-1]
                    
                    # Устанавливаем переменную окружения
                    os.environ[key] = value
                    print(f"✅ Загружена переменная: {key}")
        
        print(f"\n🎯 Всего загружено переменных: {len([k for k in os.environ.keys() if k in ['SECRET_KEY', 'DB_ENGINE', 'DB_NAME', 'DB_USER', 'DB_PASSWORD', 'DB_HOST', 'DB_PORT', 'COINGECKO_API_KEY', 'JWT_ACCESS_TOKEN_LIFETIME', 'JWT_REFRESH_TOKEN_LIFETIME', 'CORS_ALLOWED_ORIGINS', 'DEBUG', 'ALLOWED_HOSTS']])}")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при загрузке .env файла: {e}")
        return False

def main():
    """Основная функция"""
    print("🔄 Загружаем переменные из .env файла...")
    
    # Загружаем переменные из .env
    if not load_env_file():
        print("❌ Не удалось загрузить переменные окружения!")
        sys.exit(1)
    
    print("\n🔍 Проверяем загруженные переменные:")
    print(f"SECRET_KEY: {repr(os.getenv('SECRET_KEY'))}")
    print(f"DB_PASSWORD: {repr(os.getenv('DB_PASSWORD'))}")
    print(f"COINGECKO_API_KEY: {repr(os.getenv('COINGECKO_API_KEY'))}")
    
    print("\n🚀 Запускаем Django сервер...")
    
    # Запускаем Django команду
    django_command = sys.argv[1:] if len(sys.argv) > 1 else ['runserver', '0.0.0.0:8000']
    
    try:
        # Импортируем Django и запускаем команду
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
        
        from django.core.management import execute_from_command_line
        execute_from_command_line(['manage.py'] + django_command)
        
    except ImportError as e:
        print(f"❌ Ошибка импорта Django: {e}")
        print("💡 Убедитесь, что виртуальное окружение активировано")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Ошибка при запуске Django: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 