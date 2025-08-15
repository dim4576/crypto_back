import os
import json
from datetime import datetime
from django.core.management.base import BaseCommand
from django.conf import settings
from api.models import Coins


class Command(BaseCommand):
    help = 'Создает резервную копию всех монет с автоматическим именем файла'

    def add_arguments(self, parser):
        parser.add_argument(
            '--directory',
            type=str,
            default='backups',
            help='Папка для сохранения резервных копий (по умолчанию: backups)'
        )
        parser.add_argument(
            '--keep-count',
            type=int,
            default=5,
            help='Количество резервных копий для хранения (по умолчанию: 5)'
        )
        parser.add_argument(
            '--pretty',
            action='store_true',
            help='Форматировать JSON с отступами для читаемости'
        )

    def handle(self, *args, **options):
        backup_dir = options['directory']
        keep_count = options['keep_count']
        pretty = options['pretty']
        
        # Создаем папку для резервных копий если её нет
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
            self.stdout.write(f'📁 Создана папка: {backup_dir}')
        
        # Генерируем имя файла с текущей датой и временем
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'coins_backup_{timestamp}.json'
        filepath = os.path.join(backup_dir, filename)
        
        self.stdout.write(f'🔄 Создаем резервную копию: {filepath}')
        
        try:
            # Получаем все монеты
            coins = Coins.objects.all()
            total_coins = coins.count()
            
            if total_coins == 0:
                self.stdout.write(
                    self.style.WARNING('⚠️ В базе данных нет монет для резервного копирования')
                )
                return
            
            self.stdout.write(f'📊 Найдено {total_coins} монет для резервного копирования')
            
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
            
            # Создаем финальную структуру данных с метаданными
            final_data = {
                'coins': export_data,
                'metadata': {
                    'export_date': datetime.now().isoformat(),
                    'total_coins': total_coins,
                    'database_engine': settings.DATABASES['default']['ENGINE'],
                    'export_command': 'python manage.py backup_coins',
                    'backup_type': 'automated_backup'
                }
            }
            
            # Определяем параметры записи JSON
            json_kwargs = {}
            if pretty:
                json_kwargs['indent'] = 2
                json_kwargs['ensure_ascii'] = False
                json_kwargs['separators'] = (',', ': ')
            
            # Записываем в файл
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(final_data, f, **json_kwargs)
            
            # Получаем размер файла
            file_size = os.path.getsize(filepath)
            file_size_mb = file_size / (1024 * 1024)
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'✅ Резервная копия создана успешно!\n'
                    f'📁 Файл: {filepath}\n'
                    f'📊 Монет в копии: {total_coins}\n'
                    f'💾 Размер файла: {file_size_mb:.2f} MB'
                )
            )
            
            # Показываем статистику
            self.stdout.write('\n📈 Статистика резервной копии:')
            self.stdout.write(f'  • Монеты с ценой: {len([c for c in export_data if c["price"] is not None])}')
            self.stdout.write(f'  • Монеты с объемом: {len([c for c in export_data if c["vol"] is not None])}')
            self.stdout.write(f'  • Монеты с изменением цены: {len([c for c in export_data if c["change"] is not None])}')
            self.stdout.write(f'  • Монеты с последним обновлением: {len([c for c in export_data if c["last_update"] is not None])}')
            
            # Очищаем старые резервные копии
            self.cleanup_old_backups(backup_dir, keep_count)
            
            # Показываем список всех резервных копий
            self.show_backup_list(backup_dir)
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Ошибка при создании резервной копии: {str(e)}')
            )
            raise

    def cleanup_old_backups(self, backup_dir, keep_count):
        """Удаляет старые резервные копии, оставляя только указанное количество"""
        try:
            # Получаем список всех файлов резервных копий
            backup_files = []
            for filename in os.listdir(backup_dir):
                if filename.startswith('coins_backup_') and filename.endswith('.json'):
                    filepath = os.path.join(backup_dir, filename)
                    backup_files.append((filepath, os.path.getmtime(filepath)))
            
            # Сортируем по времени создания (новые в конце)
            backup_files.sort(key=lambda x: x[1])
            
            # Удаляем старые файлы
            if len(backup_files) > keep_count:
                files_to_delete = backup_files[:-keep_count]
                for filepath, _ in files_to_delete:
                    os.remove(filepath)
                    self.stdout.write(f'🗑️ Удалена старая резервная копия: {os.path.basename(filepath)}')
                
                self.stdout.write(f'🧹 Очистка завершена: удалено {len(files_to_delete)} старых копий')
            
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(f'⚠️ Ошибка при очистке старых резервных копий: {str(e)}')
            )

    def show_backup_list(self, backup_dir):
        """Показывает список всех резервных копий"""
        try:
            backup_files = []
            for filename in os.listdir(backup_dir):
                if filename.startswith('coins_backup_') and filename.endswith('.json'):
                    filepath = os.path.join(backup_dir, filename)
                    file_size = os.path.getsize(filepath)
                    file_size_mb = file_size / (1024 * 1024)
                    backup_files.append((filename, file_size_mb, os.path.getmtime(filepath)))
            
            if backup_files:
                # Сортируем по времени создания (новые в начале)
                backup_files.sort(key=lambda x: x[2], reverse=True)
                
                self.stdout.write(f'\n📋 Доступные резервные копии в папке {backup_dir}:')
                for filename, size_mb, mtime in backup_files:
                    date_str = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
                    self.stdout.write(f'  • {filename} ({size_mb:.2f} MB) - {date_str}')
            
        except Exception as e:
            self.stdout.write(
                self.style.WARNING(f'⚠️ Ошибка при получении списка резервных копий: {str(e)}')
            ) 