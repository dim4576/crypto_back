import requests
import json

# Базовый URL
BASE_URL = "http://localhost:8000/api"

def test_coins_list():
    """Тест получения списка монет"""
    print("🔍 Тестируем получение списка монет...")
    
    # Базовый запрос
    response = requests.get(f"{BASE_URL}/coins/")
    print(f"Статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Успешно! Получено {len(data['data'])} монет")
        print(f"Всего монет: {data['pagination']['total_count']}")
        print(f"Страница: {data['pagination']['page']} из {data['pagination']['total_pages']}")
        
        # Показываем первые 3 монеты
        print("\nПервые 3 монеты:")
        for i, coin in enumerate(data['data'][:3]):
            print(f"  {i+1}. {coin['symbol']} - {coin['name']} (${coin['price'] if coin['price'] else 'N/A'})")
    else:
        print(f"❌ Ошибка: {response.text}")
    
    print("-" * 50)

def test_coins_search():
    """Тест поиска монет"""
    print("🔍 Тестируем поиск монет...")
    
    # Поиск по символу
    response = requests.get(f"{BASE_URL}/coins/search/?q=bitcoin")
    print(f"Поиск 'bitcoin' - статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Найдено {data['count']} монет")
        for coin in data['data'][:3]:
            print(f"  - {coin['symbol']} - {coin['name']}")
    else:
        print(f"❌ Ошибка: {response.text}")
    
    print("-" * 50)

def test_coins_statistics():
    """Тест получения статистики"""
    print("🔍 Тестируем получение статистики...")
    
    response = requests.get(f"{BASE_URL}/coins/statistics/")
    print(f"Статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        stats = data['data']
        print(f"✅ Статистика получена!")
        print(f"Всего монет: {stats['total_coins']}")
        print(f"С ценой: {stats['price_statistics']['with_price']} ({stats['price_statistics']['percentage_with_price']}%)")
        print(f"С объемом: {stats['volume_statistics']['with_volume']} ({stats['volume_statistics']['percentage_with_volume']}%)")
        print(f"С изменением цены: {stats['change_statistics']['with_change']} ({stats['change_statistics']['percentage_with_change']}%)")
        
        print("\nТоп-3 по цене:")
        for i, coin in enumerate(stats['top_by_price'][:3]):
            print(f"  {i+1}. {coin['symbol']} - ${coin['price']}")
    else:
        print(f"❌ Ошибка: {response.text}")
    
    print("-" * 50)

def test_coins_health():
    """Тест проверки здоровья данных"""
    print("🔍 Тестируем проверку здоровья данных...")
    
    response = requests.get(f"{BASE_URL}/coins/health/")
    print(f"Статус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        health = data['data']
        print(f"✅ Статус здоровья: {health['status']}")
        print(f"Качество данных: {health['quality_percentage']}%")
        print(f"Последнее обновление: {health['latest_update']}")
    else:
        print(f"❌ Ошибка: {response.text}")
    
    print("-" * 50)

def test_coin_detail():
    """Тест получения деталей монеты"""
    print("🔍 Тестируем получение деталей монеты...")
    
    # Попробуем найти Bitcoin
    response = requests.get(f"{BASE_URL}/coins/search/?q=bitcoin")
    if response.status_code == 200:
        data = response.json()
        if data['data']:
            bitcoin = data['data'][0]
            coin_id = bitcoin['coin_id']
            
            # Получаем детали
            detail_response = requests.get(f"{BASE_URL}/coins/{coin_id}/")
            print(f"Детали для {bitcoin['symbol']} - статус: {detail_response.status_code}")
            
            if detail_response.status_code == 200:
                detail_data = detail_response.json()
                coin = detail_data['data']
                print(f"✅ Детали получены!")
                print(f"  Символ: {coin['symbol']}")
                print(f"  Название: {coin['name']}")
                print(f"  Цена: ${coin['price'] if coin['price'] else 'N/A'}")
                print(f"  Объем: {coin['vol'] if coin['vol'] else 'N/A'}")
                print(f"  Изменение: {coin['change'] if coin['change'] else 'N/A'}%")
            else:
                print(f"❌ Ошибка при получении деталей: {detail_response.text}")
        else:
            print("❌ Bitcoin не найден")
    else:
        print(f"❌ Ошибка поиска: {response.text}")
    
    print("-" * 50)

if __name__ == "__main__":
    print("🚀 Тестируем API для монет")
    print("=" * 50)
    
    try:
        test_coins_list()
        test_coins_search()
        test_coins_statistics()
        test_coins_health()
        test_coin_detail()
        
        print("✅ Все тесты завершены!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Ошибка подключения к серверу. Убедитесь, что сервер запущен на http://localhost:8000")
    except Exception as e:
        print(f"❌ Ошибка: {e}") 