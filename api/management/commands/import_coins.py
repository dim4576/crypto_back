import os
import json
from decimal import Decimal, InvalidOperation
from datetime import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from api.models import Coins


class Command(BaseCommand):
    help = 'Импортирует монеты из JSON файла в базу данных'

    def add_arguments(self, parser):
        parser.add_argument(
            'input_file',
            type=str,
            help='Путь к JSON файлу для импорта'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Показать данные без импорта в базу данных'
        )
        parser.add_argument(
            '--update-existing',
            action='store_true',
            help='Обновлять существующие монеты вместо пропуска'
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Очистить все существующие монеты перед импортом'
        )

    def handle(self, *args, **options):
        input_file = options['input_file']
        dry_run = options['dry_run']
        update_existing = options['update_existing']
        clear_existing = options['clear_existing']
        
        self.stdout.write(f'🔄 Начинаем импорт монет из файла {input_file}...')
        
        if not os.path.exists(input_file):
            self.stdout.write(
                self.style.ERROR(f'❌ Файл {input_file} не найден!')
            )
            return
        
        try:
            # Читаем JSON файл
            with open(input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Проверяем структуру данных
            if 'coins' not in data:
                self.stdout.write(
                    self.style.ERROR('❌ Неверный формат файла: отсутствует ключ "coins"')
                )
                return
            
            coins_data = data['coins']
            total_coins = len(coins_data)
            
            if total_coins == 0:
                self.stdout.write(
                    self.style.WARNING('⚠️ В файле нет монет для импорта')
                )
                return
            
            self.stdout.write(f'📊 Найдено {total_coins} монет для импорта')
            
            # Показываем метаданные если есть
            if 'metadata' in data:
                metadata = data['metadata']
                self.stdout.write('\n📋 Метаданные файла:')
                if 'export_date' in metadata:
                    self.stdout.write(f'  • Дата экспорта: {metadata["export_date"]}')
                if 'total_coins' in metadata:
                    self.stdout.write(f'  • Количество монет: {metadata["total_coins"]}')
                if 'database_engine' in metadata:
                    self.stdout.write(f'  • База данных: {metadata["database_engine"]}')
            
            if dry_run:
                self.stdout.write('\n🔍 Режим dry-run - данные не будут изменены')
                self.stdout.write('\n📋 Первые 3 монеты из файла:')
                for i, coin in enumerate(coins_data[:3]):
                    self.stdout.write(f'  {i+1}. {coin.get("symbol", "N/A")} ({coin.get("name", "N/A")})')
                    if coin.get("price"):
                        self.stdout.write(f'     Цена: ${coin["price"]}')
                    if coin.get("vol"):
                        self.stdout.write(f'     Объем: ${coin["vol"]}')
                return
            
            # Начинаем транзакцию
            with transaction.atomic():
                # Очищаем существующие монеты если требуется
                if clear_existing:
                    existing_count = Coins.objects.count()
                    Coins.objects.all().delete()
                    self.stdout.write(f'🗑️ Удалено {existing_count} существующих монет')
                
                # Импортируем монеты
                imported_count = 0
                updated_count = 0
                skipped_count = 0
                errors = []
                
                for coin_data in coins_data:
                    try:
                        # Проверяем обязательные поля
                        if not coin_data.get('coin_id') or not coin_data.get('symbol'):
                            errors.append(f"Пропущена монета: отсутствуют обязательные поля (coin_id: {coin_data.get('coin_id')}, symbol: {coin_data.get('symbol')})")
                            skipped_count += 1
                            continue
                        
                        # Проверяем существование монеты
                        existing_coin = None
                        try:
                            existing_coin = Coins.objects.get(coin_id=coin_data['coin_id'])
                        except Coins.DoesNotExist:
                            pass
                        
                        if existing_coin and not update_existing:
                            # Пропускаем существующую монету
                            skipped_count += 1
                            continue
                        
                        # Подготавливаем данные для сохранения
                        coin_fields = {
                            'coin_id': coin_data['coin_id'],
                            'symbol': coin_data['symbol'],
                            'name': coin_data.get('name', ''),
                        }
                        
                        # Обрабатываем числовые поля
                        if coin_data.get('price') is not None:
                            try:
                                coin_fields['price'] = Decimal(str(coin_data['price']))
                            except (InvalidOperation, ValueError):
                                pass
                        
                        if coin_data.get('vol') is not None:
                            try:
                                coin_fields['vol'] = Decimal(str(coin_data['vol']))
                            except (InvalidOperation, ValueError):
                                pass
                        
                        if coin_data.get('change') is not None:
                            try:
                                coin_fields['change'] = Decimal(str(coin_data['change']))
                            except (InvalidOperation, ValueError):
                                pass
                        
                        # Обрабатываем даты
                        if coin_data.get('last_update'):
                            try:
                                coin_fields['last_update'] = datetime.fromisoformat(coin_data['last_update'].replace('Z', '+00:00'))
                            except (ValueError, TypeError):
                                pass
                        
                        if existing_coin and update_existing:
                            # Обновляем существующую монету
                            for field, value in coin_fields.items():
                                setattr(existing_coin, field, value)
                            existing_coin.save()
                            updated_count += 1
                        else:
                            # Создаем новую монету
                            Coins.objects.create(**coin_fields)
                            imported_count += 1
                        
                    except Exception as e:
                        error_msg = f"Ошибка при импорте монеты {coin_data.get('coin_id', 'unknown')}: {str(e)}"
                        errors.append(error_msg)
                        self.stdout.write(self.style.WARNING(f"⚠️ {error_msg}"))
                
                # Показываем результаты
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\n✅ Импорт завершен успешно!\n'
                        f'📥 Новых монет импортировано: {imported_count}\n'
                        f'🔄 Существующих монет обновлено: {updated_count}\n'
                        f'⏭️ Пропущено: {skipped_count}\n'
                        f'❌ Ошибок: {len(errors)}'
                    )
                )
                
                if errors:
                    self.stdout.write('\n⚠️ Ошибки при импорте:')
                    for error in errors[:5]:  # Показываем только первые 5 ошибок
                        self.stdout.write(f'  • {error}')
                    if len(errors) > 5:
                        self.stdout.write(f'  • ... и еще {len(errors) - 5} ошибок')
                
                # Показываем статистику базы данных
                total_in_db = Coins.objects.count()
                self.stdout.write(f'\n📊 Всего монет в базе данных: {total_in_db}')
                
        except json.JSONDecodeError as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Ошибка при парсинге JSON: {str(e)}')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Ошибка при импорте: {str(e)}')
            )
            raise 