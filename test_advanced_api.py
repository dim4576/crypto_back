import requests
import json

# Базовый URL
BASE_URL = "http://localhost:8000/api"

def test_coins_filtering():
    """Тест фильтрации монет"""
    print("🔍 Тестируем фильтрацию монет...")
    
    # Фильтр по минимальной цене
    response = requests.get(f"{BASE_URL}/coins/?min_price=1000")
    print(f"Фильтр min_price=1000 - статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Найдено {len(data['data'])} монет с ценой >= $1000")
        for coin in data['data'][:3]:
            print(f"  - {coin['symbol']}: ${coin['price']}")
    else:
        print(f"❌ Ошибка: {response.text}")
    
    print("-" * 50)

def test_coins_pagination():
    """Тест пагинации"""
    print("🔍 Тестируем пагинацию...")
    
    # Первая страница
    response1 = requests.get(f"{BASE_URL}/coins/?page=1&page_size=5")
    print(f"Страница 1 (5 монет) - статус: {response1.status_code}")
    
    if response1.status_code == 200:
        data1 = response1.json()
        print(f"✅ Страница 1: {len(data1['data'])} монет")
        print(f"Всего страниц: {data1['pagination']['total_pages']}")
        print(f"Всего монет: {data1['pagination']['total_count']}")
        
        # Вторая страница
        response2 = requests.get(f"{BASE_URL}/coins/?page=2&page_size=5")
        if response2.status_code == 200:
            data2 = response2.json()
            print(f"✅ Страница 2: {len(data2['data'])} монет")
            
            # Проверяем, что монеты разные
            page1_symbols = [coin['symbol'] for coin in data1['data']]
            page2_symbols = [coin['symbol'] for coin in data2['data']]
            
            if set(page1_symbols) != set(page2_symbols):
                print("✅ Страницы содержат разные монеты")
            else:
                print("⚠️ Страницы содержат одинаковые монеты")
        else:
            print(f"❌ Ошибка страницы 2: {response2.text}")
    else:
        print(f"❌ Ошибка: {response1.text}")
    
    print("-" * 50)

def test_coins_sorting():
    """Тест сортировки"""
    print("🔍 Тестируем сортировку...")
    
    # Сортировка по цене по убыванию
    response = requests.get(f"{BASE_URL}/coins/?sort_by=price&sort_order=desc&page_size=10")
    print(f"Сортировка по цене (desc) - статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Получено {len(data['data'])} монет")
        
        # Проверяем, что цены идут по убыванию
        prices = [coin['price'] for coin in data['data'] if coin['price'] is not None]
        if prices == sorted(prices, reverse=True):
            print("✅ Сортировка по цене работает корректно")
            print("Топ-5 по цене:")
            for i, coin in enumerate(data['data'][:5]):
                print(f"  {i+1}. {coin['symbol']}: ${coin['price']}")
        else:
            print("⚠️ Сортировка работает некорректно")
    else:
        print(f"❌ Ошибка: {response.text}")
    
    print("-" * 50)

def test_coins_search_advanced():
    """Тест расширенного поиска"""
    print("🔍 Тестируем расширенный поиск...")
    
    # Поиск по символу
    queries = ['btc', 'eth', 'doge', 'sol']
    
    for query in queries:
        response = requests.get(f"{BASE_URL}/coins/search/?q={query}")
        print(f"Поиск '{query}' - статус: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  ✅ Найдено {data['count']} монет")
            for coin in data['data'][:2]:  # Показываем первые 2
                print(f"    - {coin['symbol']} - {coin['name']}")
        else:
            print(f"  ❌ Ошибка: {response.text}")
    
    print("-" * 50)

def test_bulk_update():
    """Тест массового обновления"""
    print("🔍 Тестируем массовое обновление...")
    
    # Тестовые данные для обновления
    test_data = [
        {
            "coin_id": "test-coin-1",
            "symbol": "TEST1",
            "name": "Test Coin 1",
            "price": 1.23,
            "vol": 1000.0,
            "change": 5.5
        },
        {
            "coin_id": "test-coin-2", 
            "symbol": "TEST2",
            "name": "Test Coin 2",
            "price": 2.34,
            "vol": 2000.0,
            "change": -2.1
        }
    ]
    
    response = requests.post(
        f"{BASE_URL}/coins/bulk-update/",
        json=test_data,
        headers={'Content-Type': 'application/json'}
    )
    
    print(f"Массовое обновление - статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Обновлено {data['updated_count']} монет")
        print(f"Обработано: {data['total_processed']}")
        if data['errors']:
            print(f"Ошибки: {data['errors']}")
    else:
        print(f"❌ Ошибка: {response.text}")
    
    print("-" * 50)

if __name__ == "__main__":
    print("🚀 Тестируем продвинутые функции API для монет")
    print("=" * 60)
    
    try:
        test_coins_filtering()
        test_coins_pagination()
        test_coins_sorting()
        test_coins_search_advanced()
        test_bulk_update()
        
        print("✅ Все продвинутые тесты завершены!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения к серверу. Убедитесь, что сервер запущен на http://localhost:8000")
    except Exception as e:
        print(f"❌ Ошибка: {e}") 