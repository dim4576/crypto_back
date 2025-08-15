#!/usr/bin/env python3
"""
Примеры использования API
"""

import requests
import json

BASE_URL = "http://localhost:8000/api"

def register_user(username, email, password):
    """Регистрация пользователя"""
    url = f"{BASE_URL}/auth/register/"
    data = {
        "username": username,
        "email": email,
        "password": password,
        "first_name": "Иван",
        "last_name": "Иванов"
    }
    response = requests.post(url, json=data)
    return response.json()

def login_user(username, password):
    """Вход в систему"""
    url = f"{BASE_URL}/auth/login/"
    data = {
        "username": username,
        "password": password
    }
    response = requests.post(url, json=data)
    return response.json()

def get_user_info(token):
    """Получение информации о пользователе"""
    url = f"{BASE_URL}/users/me/"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response.json()

def create_post(token, title, content):
    """Создание поста"""
    url = f"{BASE_URL}/posts/"
    headers = {"Authorization": f"Bearer {token}"}
    data = {
        "title": title,
        "content": content,
        "is_published": True
    }
    response = requests.post(url, json=data, headers=headers)
    return response.json()

def get_posts():
    """Получение списка постов"""
    url = f"{BASE_URL}/posts/"
    response = requests.get(url)
    return response.json()

def update_profile(token, bio):
    """Обновление профиля"""
    url = f"{BASE_URL}/profiles/me/"
    headers = {"Authorization": f"Bearer {token}"}
    data = {"bio": bio}
    response = requests.put(url, json=data, headers=headers)
    return response.json()

if __name__ == "__main__":
    print("=== Примеры использования API ===\n")
    
    # 1. Регистрация пользователя
    print("1. Регистрация пользователя:")
    register_result = register_user("testuser", "test@example.com", "testpass123")
    print(json.dumps(register_result, indent=2, ensure_ascii=False))
    print()
    
    # 2. Вход в систему
    print("2. Вход в систему:")
    login_result = login_user("testuser", "testpass123")
    print(json.dumps(login_result, indent=2, ensure_ascii=False))
    print()
    
    if 'access' in login_result:
        token = login_result['access']
        
        # 3. Получение информации о пользователе
        print("3. Информация о пользователе:")
        user_info = get_user_info(token)
        print(json.dumps(user_info, indent=2, ensure_ascii=False))
        print()
        
        # 4. Создание поста
        print("4. Создание поста:")
        post_result = create_post(token, "Мой первый пост", "Содержание поста...")
        print(json.dumps(post_result, indent=2, ensure_ascii=False))
        print()
        
        # 5. Обновление профиля
        print("5. Обновление профиля:")
        profile_result = update_profile(token, "Это мой профиль")
        print(json.dumps(profile_result, indent=2, ensure_ascii=False))
        print()
    
    # 6. Получение списка постов
    print("6. Список постов:")
    posts = get_posts()
    print(json.dumps(posts, indent=2, ensure_ascii=False))
    print()
    
    print("=== Документация API ===")
    print("Swagger UI: http://localhost:8000/swagger/")
    print("ReDoc: http://localhost:8000/redoc/") 