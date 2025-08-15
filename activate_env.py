#!/usr/bin/env python3
"""
Скрипт для активации виртуального окружения и загрузки переменных из .env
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

def activate_venv():
    """Активирует виртуальное окружение"""
    venv_scripts = os.path.join('venv', 'Scripts')
    if os.path.exists(venv_scripts):
        # Добавляем Scripts в PATH
        current_path = os.environ.get('PATH', '')
        os.environ['PATH'] = f"{os.path.abspath(venv_scripts)};{current_path}"
        
        # Устанавливаем VIRTUAL_ENV
        os.environ['VIRTUAL_ENV'] = os.path.abspath('venv')
        
        print(f"✅ Виртуальное окружение активировано: {os.environ['VIRTUAL_ENV']}")
        return True
    else:
        print("❌ Папка venv/Scripts не найдена!")
        return False

def main():
    """Основная функция"""
    print("🔄 Активируем виртуальное окружение и загружаем переменные...")
    
    # Активируем виртуальное окружение
    if not activate_venv():
        return
    
    # Загружаем переменные из .env
    if not load_env_file():
        return
    
    print("\n🔍 Проверяем загруженные переменные:")
    print(f"SECRET_KEY: {repr(os.getenv('SECRET_KEY'))}")
    print(f"DB_PASSWORD: {repr(os.getenv('DB_PASSWORD'))}")
    print(f"COINGECKO_API_KEY: {repr(os.getenv('COINGECKO_API_KEY'))}")
    
    print("\n🎉 Готово! Теперь можно запускать Django сервер.")
    print("💡 Для запуска используйте: python manage.py runserver")

if __name__ == "__main__":
    main() 