import os
import json
from decimal import Decimal
from datetime import datetime
from django.core.management.base import BaseCommand
from django.conf import settings
from api.models import Coins


class Command(BaseCommand):
    help = 'Экспортирует все монеты в JSON файл backup.json'

    def add_arguments(self, parser):
        parser.add_argument(
            '--output',
            type=str,
            default='backup.json',
            help='Имя выходного файла (по умолчанию: backup.json)'
        )
        parser.add_argument(
            '--pretty',
            action='store_true',
            help='Форматировать JSON с отступами для читаемости'
        )
        parser.add_argument(
            '--include-metadata',
            action='store_true',
            help='Включить метаданные экспорта (дата, количество монет)'
        )

    def handle(self, *args, **options):
        output_file = options['output']
        pretty = options['pretty']
        include_metadata = options['include_metadata']
        
        self.stdout.write(f'🔄 Начинаем экспорт монет в файл {output_file}...')
        
        try:
            # Получаем все монеты
            coins = Coins.objects.all()
            total_coins = coins.count()
            
            if total_coins == 0:
                self.stdout.write(
                    self.style.WARNING('⚠️ В базе данных нет монет для экспорта')
                )
                return
            
            self.stdout.write(f'📊 Найдено {total_coins} монет для экспорта')
            
            # Подготавливаем данные для экспорта
            export_data = []
            
            for coin in coins:
                coin_data = {
                    'id': coin.id,
                    'coin_id': coin.coin_id,
                    'symbol': coin.symbol,
                    'name': coin.name,
                    'price': float(coin.price) if coin.price else None,
                    'vol': float(coin.vol) if coin.vol else None,
                    'change': float(coin.change) if coin.change else None,
                    'last_update': coin.last_update.isoformat() if coin.last_update else None
                }
                export_data.append(coin_data)
            
            # Создаем финальную структуру данных
            final_data = {
                'coins': export_data
            }
            
            # Добавляем метаданные если требуется
            if include_metadata:
                final_data['metadata'] = {
                    'export_date': datetime.now().isoformat(),
                    'total_coins': total_coins,
                    'database_engine': settings.DATABASES['default']['ENGINE'],
                    'django_version': getattr(settings, 'DJANGO_VERSION', 'Unknown'),
                    'export_command': 'python manage.py export_coins'
                }
            
            # Определяем параметры записи JSON
            json_kwargs = {}
            if pretty:
                json_kwargs['indent'] = 2
                json_kwargs['ensure_ascii'] = False
                json_kwargs['separators'] = (',', ': ')
            
            # Записываем в файл
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(final_data, f, **json_kwargs)
            
            # Получаем размер файла
            file_size = os.path.getsize(output_file)
            file_size_mb = file_size / (1024 * 1024)
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'✅ Экспорт завершен успешно!\n'
                    f'📁 Файл: {output_file}\n'
                    f'📊 Монет экспортировано: {total_coins}\n'
                    f'💾 Размер файла: {file_size_mb:.2f} MB'
                )
            )
            
            # Показываем статистику
            self.stdout.write('\n📈 Статистика экспорта:')
            self.stdout.write(f'  • Монеты с ценой: {len([c for c in export_data if c["price"] is not None])}')
            self.stdout.write(f'  • Монеты с объемом: {len([c for c in export_data if c["vol"] is not None])}')
            self.stdout.write(f'  • Монеты с изменением цены: {len([c for c in export_data if c["change"] is not None])}')
            self.stdout.write(f'  • Монеты с последним обновлением: {len([c for c in export_data if c["last_update"] is not None])}')
            
            # Показываем пример данных
            if export_data:
                self.stdout.write('\n📋 Пример экспортированных данных:')
                sample_coin = export_data[0]
                self.stdout.write(f'  • {sample_coin["symbol"]} ({sample_coin["name"]})')
                if sample_coin["price"]:
                    self.stdout.write(f'    Цена: ${sample_coin["price"]:.6f}')
                if sample_coin["vol"]:
                    self.stdout.write(f'    Объем: ${sample_coin["vol"]:.2f}')
                if sample_coin["change"]:
                    self.stdout.write(f'    Изменение: {sample_coin["change"]:.2f}%')
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Ошибка при экспорте: {str(e)}')
            )
            raise 