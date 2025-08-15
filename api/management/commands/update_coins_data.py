import os
import requests
import json
from decimal import Decimal, InvalidOperation
from datetime import datetime
import time
from django.core.management.base import BaseCommand
from django.conf import settings

from api.models import Coins


class Command(BaseCommand):
    help = 'Получает актуальные данные о монетах через API CoinGecko и обновляет модель Coins'

    def add_arguments(self, parser):
        parser.add_argument(
            '--batch-size',
            type=int,
            default=500,
            help='Размер пакета для обработки монет (по умолчанию 500)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Показать данные без обновления базы данных'
        )
        parser.add_argument(
            '--delay',
            type=float,
            default=10.0,
            help='Задержка между запросами в секундах (по умолчанию 10.0)'
        )

    def safe_decimal_conversion(self, value):
        """Безопасное преобразование значения в Decimal"""
        if value is None:
            return None
        
        try:
            # Преобразуем в строку и убираем научную нотацию
            str_value = str(value)
            if 'e' in str_value.lower():
                # Для научной нотации используем float, затем Decimal
                float_value = float(str_value)
                return Decimal(str(float_value))
            else:
                return Decimal(str_value)
        except (InvalidOperation, ValueError, TypeError):
            return None

    def handle(self, *args, **options):
        batch_size = options['batch_size']
        dry_run = options['dry_run']
        delay = options['delay']
        
        # Получаем все coin_id из модели
        all_coins = Coins.objects.values_list('coin_id', flat=True)
        total_coins = len(all_coins)
        
        if total_coins == 0:
            self.stdout.write(
                self.style.WARNING('В базе данных нет монет для обновления')
            )
            return
        
        self.stdout.write(f'Найдено {total_coins} монет в базе данных')
        self.stdout.write(f'Размер пакета: {batch_size}, задержка: {delay} сек')
        
        # API ключ
        api_key = os.getenv('COINGECKO_API_KEY')
        
        # Базовый URL API
        base_url = 'https://api.coingecko.com/api/v3/simple/price'
        
        # Обрабатываем монеты пакетами
        updated_count = 0
        error_count = 0
        rate_limit_count = 0
        
        for i in range(0, total_coins, batch_size):
            batch_coins = list(all_coins[i:i + batch_size])
            coin_ids = ','.join(batch_coins)
            
            self.stdout.write(f'Обрабатываем пакет {i//batch_size + 1}: {len(batch_coins)} монет')
            
            # Параметры запроса
            params = {
                'vs_currencies': 'usd',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true',
                'include_24hr_change': 'true',
                'include_last_updated_at': 'true',
                'precision': 'full',
                'ids': coin_ids
            }
            
            # Заголовки
            headers = {
                'x_cg_demo_api_key': api_key
            }
            
            max_retries = 3
            retry_count = 0
            
            while retry_count < max_retries:
                try:
                    # Выполняем запрос к API
                    response = requests.get(base_url, params=params, headers=headers, timeout=30)
                    
                    if response.status_code == 429:
                        rate_limit_count += 1
                        wait_time = (2 ** retry_count) * 5  # Экспоненциальная задержка
                        self.stdout.write(
                            self.style.WARNING(
                                f'Превышен лимит запросов (429). Ожидаем {wait_time} секунд...'
                            )
                        )
                        time.sleep(wait_time)
                        retry_count += 1
                        continue
                    
                    response.raise_for_status()
                    
                    data = response.json()
                    
                    if dry_run:
                        self.stdout.write(f'Полученные данные (первые 3 записи):')
                        for j, (coin_id, coin_data) in enumerate(list(data.items())[:3]):
                            self.stdout.write(f'  {coin_id}: {json.dumps(coin_data, indent=2)}')
                        break
                    
                    # Обновляем данные в базе
                    for coin_id, coin_data in data.items():
                        try:
                            coin = Coins.objects.get(coin_id=coin_id)
                            
                            # Безопасно обновляем поля
                            if 'usd' in coin_data:
                                price = self.safe_decimal_conversion(coin_data['usd'])
                                if price is not None:
                                    coin.price = price
                            
                            if 'usd_24h_vol' in coin_data:
                                vol = self.safe_decimal_conversion(coin_data['usd_24h_vol'])
                                if vol is not None:
                                    coin.vol = vol
                            
                            if 'usd_24h_change' in coin_data:
                                change = self.safe_decimal_conversion(coin_data['usd_24h_change'])
                                if change is not None:
                                    coin.change = change
                            
                            if 'last_updated_at' in coin_data:
                                # Конвертируем timestamp в datetime
                                timestamp = coin_data['last_updated_at']
                                if timestamp:
                                    try:
                                        coin.last_update = datetime.fromtimestamp(timestamp)
                                    except (ValueError, OSError):
                                        pass  # Игнорируем ошибки с timestamp
                            
                            coin.save()
                            updated_count += 1
                            
                        except Coins.DoesNotExist:
                            self.stdout.write(
                                self.style.WARNING(f'Монета с coin_id {coin_id} не найдена в базе')
                            )
                            error_count += 1
                        except Exception as e:
                            self.stdout.write(
                                self.style.ERROR(f'Ошибка при обновлении {coin_id}: {e}')
                            )
                            error_count += 1
                    
                    # Успешный запрос, выходим из цикла повторных попыток
                    break
                    
                except requests.exceptions.RequestException as e:
                    if retry_count < max_retries - 1:
                        retry_count += 1
                        wait_time = (2 ** retry_count) * 2
                        self.stdout.write(
                            self.style.WARNING(
                                f'Ошибка при запросе к API: {e}. Повторная попытка {retry_count}/{max_retries} через {wait_time} сек...'
                            )
                        )
                        time.sleep(wait_time)
                        continue
                    else:
                        self.stdout.write(
                            self.style.ERROR(f'Ошибка при запросе к API после {max_retries} попыток: {e}')
                        )
                        error_count += 1
                        break
                        
                except json.JSONDecodeError as e:
                    self.stdout.write(
                        self.style.ERROR(f'Ошибка при парсинге JSON ответа: {e}')
                    )
                    error_count += 1
                    break
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Неожиданная ошибка: {e}')
                    )
                    error_count += 1
                    break
            
            # Пауза между пакетами
            if not dry_run and i + batch_size < total_coins:
                self.stdout.write(f'Ожидаем {delay} секунд перед следующим пакетом...')
                time.sleep(delay)
        
        if not dry_run:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Обновление завершено: {updated_count} монет обновлено, '
                    f'{error_count} ошибок, {rate_limit_count} превышений лимита запросов'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('Режим dry-run завершен - данные не были изменены')
            ) 