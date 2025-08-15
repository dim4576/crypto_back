from django.shortcuts import render
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from django.db import connection
from django.utils import timezone
from django.db.models import Q
from django.core.paginator import Paginator
from decimal import Decimal, InvalidOperation
import uuid
import threading
import time
import requests
import json
from datetime import datetime

from .models import Profile, Post, Coins, ProfileCoin
from .serializers import (
    UserSerializer, ProfileSerializer, PostSerializer, RegisterSerializer,
    CoinsSerializer, CoinsListSerializer, CoinsSearchSerializer, 
    CoinsBulkUpdateSerializer, CoinsStatisticsSerializer, CoinsHealthSerializer,
    CoinsUpdateProgressSerializer, CoinsUpdateStatusSerializer, CoinsBulkUpdateStatusSerializer,
    UserPasswordUpdateSerializer, ProfileCoinSerializer, ProfileCoinCreateSerializer,
    CurrentUserSerializer
)

# Глобальный словарь для хранения прогресса обновления
update_progress = {}


# Create your views here.

class AuthViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if user:
                refresh = RefreshToken.for_user(user)
                return Response({
                    'user': UserSerializer(user).data,
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                })
            else:
                return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        return Response({'error': 'Username and password required'}, status=status.HTTP_400_BAD_REQUEST)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        """
        Используем разные сериализаторы для разных действий
        """
        if self.action == 'me':
            return CurrentUserSerializer
        return UserSerializer
    
    def get_queryset(self):
        """
        Пользователи могут видеть только себя, админы - всех
        """
        if self.request.user.is_staff:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)
    
    def perform_update(self, serializer):
        """
        При обновлении пользователя проверяем права доступа
        """
        user = serializer.instance
        if not self.request.user.is_staff and user.id != self.request.user.id:
            raise PermissionError("Вы можете редактировать только свой профиль")
        serializer.save()
    
    def perform_destroy(self, instance):
        """
        При удалении пользователя проверяем права доступа
        """
        if not self.request.user.is_staff and instance.id != self.request.user.id:
            raise PermissionError("Вы можете удалить только свой профиль")
        instance.delete()
    
    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        """
        Получить/обновить информацию о текущем пользователе
        """
        if request.method == 'GET':
            serializer = self.get_serializer(request.user)
            return Response(serializer.data)
        elif request.method in ['PUT', 'PATCH']:
            serializer = self.get_serializer(request.user, data=request.data, partial=request.method == 'PATCH')
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['put', 'patch'])
    def update_user(self, request, pk=None):
        """
        Обновление конкретного пользователя (только для админов)
        """
        if not request.user.is_staff:
            return Response({
                'error': 'Доступ запрещен. Требуются права администратора.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({
                'error': 'Пользователь не найден'
            }, status=status.HTTP_404_NOT_FOUND)
        
        serializer = self.get_serializer(user, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['delete'])
    def delete_user(self, request, pk=None):
        """
        Удаление пользователя (только для админов)
        """
        if not request.user.is_staff:
            return Response({
                'error': 'Доступ запрещен. Требуются права администратора.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({
                'error': 'Пользователь не найден'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Нельзя удалить самого себя
        if user.id == request.user.id:
            return Response({
                'error': 'Нельзя удалить самого себя'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        user.delete()
        return Response({
            'message': f'Пользователь {user.username} успешно удален'
        }, status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """
        Изменение пароля текущего пользователя
        """
        serializer = UserPasswordUpdateSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Пароль успешно изменен'
            }, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def reset_password(self, request, pk=None):
        """
        Сброс пароля пользователя (только для админов)
        """
        if not request.user.is_staff:
            return Response({
                'error': 'Доступ запрещен. Требуются права администратора.'
            }, status=status.HTTP_403_FORBIDDEN)
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({
                'error': 'Пользователь не найден'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Генерируем новый пароль
        import secrets
        import string
        alphabet = string.ascii_letters + string.digits
        new_password = ''.join(secrets.choice(alphabet) for i in range(12))
        
        user.set_password(new_password)
        user.save()
        
        return Response({
            'message': f'Пароль для пользователя {user.username} сброшен',
            'new_password': new_password
        }, status=status.HTTP_200_OK)

class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get', 'put', 'patch'])
    def me(self, request):
        profile, created = Profile.objects.get_or_create(user=request.user)
        if request.method == 'GET':
            serializer = self.get_serializer(profile)
            return Response(serializer.data)
        elif request.method in ['PUT', 'PATCH']:
            serializer = self.get_serializer(profile, data=request.data, partial=request.method == 'PATCH')
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
    
    def get_queryset(self):
        return Post.objects.all()
    
    @action(detail=False, methods=['get'])
    def my_posts(self, request):
        posts = Post.objects.filter(author=request.user)
        serializer = self.get_serializer(posts, many=True)
        return Response(serializer.data)

class HealthViewSet(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['get'])
    def health(self, request):
        """
        Проверка состояния API
        Возвращает информацию о статусе сервера, базе данных и статистику
        """
        try:
            # Проверка подключения к базе данных
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                db_status = "healthy"
        except Exception as e:
            db_status = f"error: {str(e)}"
        
        # Статистика
        try:
            user_count = User.objects.count()
            profile_count = Profile.objects.count()
            post_count = Post.objects.count()
            published_posts = Post.objects.filter(is_published=True).count()
        except Exception as e:
            user_count = profile_count = post_count = published_posts = 0
        
        health_data = {
            "status": "healthy",
            "timestamp": timezone.now().isoformat(),
            "version": "1.0.0",
            "database": {
                "status": db_status,
                "connection": "sqlite" if "sqlite" in str(connection.settings_dict.get('ENGINE', '')) else "postgresql"
            },
            "statistics": {
                "users": user_count,
                "profiles": profile_count,
                "posts": post_count,
                "published_posts": published_posts
            },
            "services": {
                "api": "healthy",
                "authentication": "healthy",
                "database": "healthy" if db_status == "healthy" else "unhealthy"
            }
        }
        
        # Определяем HTTP статус
        http_status = status.HTTP_200_OK if db_status == "healthy" else status.HTTP_503_SERVICE_UNAVAILABLE
        
        return Response(health_data, status=http_status)


class CoinsViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet для работы с монетами
    """
    queryset = Coins.objects.all()
    serializer_class = CoinsListSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        """
        Переопределяем queryset для поддержки фильтрации и поиска
        """
        queryset = Coins.objects.all()
        
        # Фильтрация по поиску
        search = self.request.query_params.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(symbol__icontains=search) | 
                Q(name__icontains=search) |
                Q(coin_id__icontains=search)
            )
        
        # Фильтрация по символу
        symbol_filter = self.request.query_params.get('symbol', '')
        if symbol_filter:
            queryset = queryset.filter(symbol__icontains=symbol_filter)
        
        # Фильтрация по цене
        min_price = self.request.query_params.get('min_price')
        if min_price:
            try:
                min_price_decimal = Decimal(min_price)
                queryset = queryset.filter(price__gte=min_price_decimal)
            except (ValueError, TypeError):
                pass
        
        max_price = self.request.query_params.get('max_price')
        if max_price:
            try:
                max_price_decimal = Decimal(max_price)
                queryset = queryset.filter(price__lte=max_price_decimal)
            except (ValueError, TypeError):
                pass
        
        # Сортировка
        sort_by = self.request.query_params.get('sort_by', 'symbol')
        sort_order = self.request.query_params.get('sort_order', 'asc')
        
        if sort_order == 'desc':
            sort_by = f'-{sort_by}'
        
        return queryset.order_by(sort_by)
    
    def list(self, request, *args, **kwargs):
        """
        Переопределяем list для поддержки пагинации
        """
        queryset = self.get_queryset()
        
        # Параметры пагинации
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 50))
        
        # Пагинация
        paginator = Paginator(queryset, page_size)
        coins_page = paginator.get_page(page)
        
        # Сериализация
        serializer = self.get_serializer(coins_page, many=True)
        
        response_data = {
            'success': True,
            'data': serializer.data,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total_pages': paginator.num_pages,
                'total_count': paginator.count,
                'has_next': coins_page.has_next(),
                'has_previous': coins_page.has_previous(),
            }
        }
        
        return Response(response_data)
    
    def retrieve(self, request, *args, **kwargs):
        """
        Переопределяем retrieve для поддержки поиска по coin_id
        """
        coin_id = kwargs.get('pk')
        
        try:
            # Пытаемся найти по coin_id (так как это строка)
            try:
                coin = Coins.objects.get(coin_id=coin_id)
            except Coins.DoesNotExist:
                # Если не найден по coin_id, пробуем по числовому ID
                try:
                    coin = Coins.objects.get(id=int(coin_id))
                except (ValueError, Coins.DoesNotExist):
                    return Response({
                        'success': False,
                        'error': 'Монета не найдена'
                    }, status=status.HTTP_404_NOT_FOUND)
            
            serializer = self.get_serializer(coin)
            return Response({
                'success': True,
                'data': serializer.data
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """
        Получить статистику по монетам
        """
        try:
            total_coins = Coins.objects.count()
            
            # Статистика по ценам
            coins_with_price = Coins.objects.filter(price__isnull=False).count()
            coins_without_price = total_coins - coins_with_price
            
            # Статистика по объему
            coins_with_volume = Coins.objects.filter(vol__isnull=False).count()
            coins_without_volume = total_coins - coins_with_volume
            
            # Статистика по изменению цены
            coins_with_change = Coins.objects.filter(change__isnull=False).count()
            coins_without_change = total_coins - coins_with_change
            
            # Топ монет по цене
            top_by_price = Coins.objects.filter(price__isnull=False).order_by('-price')[:10]
            top_price_data = []
            for coin in top_by_price:
                top_price_data.append({
                    'symbol': coin.symbol,
                    'name': coin.name,
                    'price': float(coin.price)
                })
            
            # Топ монет по объему
            top_by_volume = Coins.objects.filter(vol__isnull=False).order_by('-vol')[:10]
            top_volume_data = []
            for coin in top_by_volume:
                top_volume_data.append({
                    'symbol': coin.symbol,
                    'name': coin.name,
                    'vol': float(coin.vol)
                })
            
            # Топ монет по изменению цены
            top_by_change = Coins.objects.filter(change__isnull=False).order_by('-change')[:10]
            top_change_data = []
            for coin in top_by_change:
                top_change_data.append({
                    'symbol': coin.symbol,
                    'name': coin.name,
                    'change': float(coin.change)
                })
            
            statistics = {
                'total_coins': total_coins,
                'price_statistics': {
                    'with_price': coins_with_price,
                    'without_price': coins_without_price,
                    'percentage_with_price': round((coins_with_price / total_coins) * 100, 2) if total_coins > 0 else 0
                },
                'volume_statistics': {
                    'with_volume': coins_with_volume,
                    'without_volume': coins_without_volume,
                    'percentage_with_volume': round((coins_with_volume / total_coins) * 100, 2) if total_coins > 0 else 0
                },
                'change_statistics': {
                    'with_change': coins_with_change,
                    'without_change': coins_without_change,
                    'percentage_with_change': round((coins_with_change / total_coins) * 100, 2) if total_coins > 0 else 0
                },
                'top_by_price': top_price_data,
                'top_by_volume': top_volume_data,
                'top_by_change': top_change_data
            }
            
            serializer = CoinsStatisticsSerializer(statistics)
            return Response({
                'success': True,
                'data': serializer.data
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        Поиск монет по различным критериям
        """
        try:
            query = request.query_params.get('q', '')
            if not query:
                return Response({
                    'success': False,
                    'error': 'Параметр поиска "q" обязателен'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Поиск по символу, названию или coin_id
            coins = Coins.objects.filter(
                Q(symbol__icontains=query) | 
                Q(name__icontains=query) |
                Q(coin_id__icontains=query)
            )[:20]  # Ограничиваем результатами
            
            serializer = CoinsSearchSerializer(coins, many=True)
            return Response({
                'success': True,
                'data': serializer.data,
                'query': query,
                'count': len(serializer.data)
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['post'])
    def bulk_update(self, request):
        """
        Массовое обновление данных о монетах
        """
        try:
            data = request.data
            
            if not isinstance(data, list):
                return Response({
                    'success': False,
                    'error': 'Ожидается список объектов'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            updated_count = 0
            errors = []
            
            for item in data:
                try:
                    # Валидация данных
                    serializer = CoinsBulkUpdateSerializer(data=item)
                    if serializer.is_valid():
                        coin_id = serializer.validated_data['coin_id']
                        
                        coin, created = Coins.objects.update_or_create(
                            coin_id=coin_id,
                            defaults={
                                'symbol': serializer.validated_data.get('symbol', ''),
                                'name': serializer.validated_data.get('name', ''),
                                'price': serializer.validated_data.get('price'),
                                'vol': serializer.validated_data.get('vol'),
                                'change': serializer.validated_data.get('change'),
                                'last_update': timezone.now()
                            }
                        )
                        updated_count += 1
                    else:
                        errors.append(f"Ошибка валидации для {item.get('coin_id', 'unknown')}: {serializer.errors}")
                        
                except Exception as e:
                    errors.append(f"Ошибка при обновлении {item.get('coin_id', 'unknown')}: {str(e)}")
            
            return Response({
                'success': True,
                'updated_count': updated_count,
                'errors': errors,
                'total_processed': len(data)
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def health(self, request):
        """
        Проверка состояния данных о монетах
        """
        try:
            total_coins = Coins.objects.count()
            
            # Проверяем последнее обновление
            latest_update = Coins.objects.filter(last_update__isnull=False).order_by('-last_update').first()
            
            # Проверяем качество данных
            coins_with_all_data = Coins.objects.filter(
                price__isnull=False,
                vol__isnull=False,
                change__isnull=False
            ).count()
            
            quality_percentage = round((coins_with_all_data / total_coins) * 100, 2) if total_coins > 0 else 0
            
            health_status = "healthy" if quality_percentage >= 80 else "warning" if quality_percentage >= 60 else "critical"
            
            health_data = {
                'status': health_status,
                'total_coins': total_coins,
                'coins_with_all_data': coins_with_all_data,
                'quality_percentage': quality_percentage,
                'latest_update': latest_update.last_update.isoformat() if latest_update else None,
                'timestamp': timezone.now().isoformat()
            }
            
            serializer = CoinsHealthSerializer(health_data)
            return Response({
                'success': True,
                'data': serializer.data
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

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

    def update_coin_data_from_api(self, coin_id):
        """Обновляет данные монеты через API CoinGecko с улучшенной обработкой ошибок"""
        try:
            # API ключ
            api_key = os.getenv('COINGECKO_API_KEY')
            
            # Базовый URL API
            base_url = 'https://api.coingecko.com/api/v3/simple/price'
            
            # Параметры запроса
            params = {
                'vs_currencies': 'usd',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true',
                'include_24hr_change': 'true',
                'include_last_updated_at': 'true',
                'precision': 'full',
                'ids': coin_id
            }
            
            # Заголовки
            headers = {
                'x_cg_demo_api_key': api_key
            }
            
            print(f"🔄 Обновляем данные для {coin_id}...")
            
            # Выполняем запрос к API с увеличенным timeout
            response = requests.get(
                base_url, 
                params=params, 
                headers=headers, 
                timeout=60  # Увеличиваем timeout до 60 секунд
            )
            
            # Обрабатываем различные HTTP статусы
            if response.status_code == 429:
                # Превышен лимит запросов
                retry_after = response.headers.get('Retry-After', 30)
                raise Exception(f"Rate limit exceeded (429). Retry after {retry_after} seconds")
            
            elif response.status_code == 403:
                # Ошибка авторизации
                raise Exception(f"API key error (403): {response.text}")
            
            elif response.status_code == 404:
                # Монета не найдена
                raise Exception(f"Coin {coin_id} not found in API (404)")
            
            elif response.status_code >= 500:
                # Ошибка сервера
                raise Exception(f"Server error ({response.status_code}): {response.text}")
            
            elif response.status_code != 200:
                # Другие HTTP ошибки
                raise Exception(f"HTTP error {response.status_code}: {response.text}")
            
            # Парсим JSON ответ
            try:
                data = response.json()
            except json.JSONDecodeError as e:
                raise Exception(f"Invalid JSON response: {str(e)}")
            
            if coin_id not in data:
                raise Exception(f"Coin {coin_id} not found in API response")
            
            coin_data = data[coin_id]
            
            # Получаем монету из базы
            try:
                coin = Coins.objects.get(coin_id=coin_id)
            except Coins.DoesNotExist:
                raise Exception(f"Coin {coin_id} not found in database")
            
            # Безопасно обновляем поля
            updated_fields = []
            
            if 'usd' in coin_data:
                price = self.safe_decimal_conversion(coin_data['usd'])
                if price is not None:
                    coin.price = price
                    updated_fields.append('price')
            
            if 'usd_24h_vol' in coin_data:
                vol = self.safe_decimal_conversion(coin_data['usd_24h_vol'])
                if vol is not None:
                    coin.vol = vol
                    updated_fields.append('volume')
            
            if 'usd_24h_change' in coin_data:
                change = self.safe_decimal_conversion(coin_data['usd_24h_change'])
                if change is not None:
                    coin.change = change
                    updated_fields.append('change')
            
            if 'last_updated_at' in coin_data:
                # Конвертируем timestamp в datetime
                timestamp = coin_data['last_updated_at']
                if timestamp:
                    try:
                        coin.last_update = datetime.fromtimestamp(timestamp)
                        updated_fields.append('last_update')
                    except (ValueError, OSError):
                        # Если не удалось конвертировать timestamp, используем текущее время
                        coin.last_update = timezone.now()
                        updated_fields.append('last_update')
            
            # Сохраняем изменения
            coin.save()
            
            if updated_fields:
                print(f"✅ {coin_id} обновлен: {', '.join(updated_fields)}")
            else:
                print(f"⚠️ {coin_id}: нет данных для обновления")
            
            return True
            
        except requests.exceptions.Timeout:
            raise Exception(f"Request timeout for {coin_id}")
        except requests.exceptions.ConnectionError:
            raise Exception(f"Connection error for {coin_id}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request error for {coin_id}: {str(e)}")
        except Exception as e:
            # Перебрасываем ошибки, которые уже обработаны
            if "Rate limit exceeded" in str(e) or "429" in str(e):
                raise e
            raise Exception(f"Update error for {coin_id}: {str(e)}")

    def update_coins_batch(self, coin_ids, progress, task_id):
        """Обновляет пакет монет через API с улучшенной отказоустойчивостью"""
        batch_size = 500  # Размер пакета для API запроса
        delay_between_batches = 30.0  # Пауза между пакетами в секундах
        
        for i in range(0, len(coin_ids), batch_size):
            batch_coins = coin_ids[i:i + batch_size]
            batch_start_time = time.time()
            
            print(f"🔄 Обрабатываем пакет {i//batch_size + 1}/{(len(coin_ids) + batch_size - 1)//batch_size}: {len(batch_coins)} монет")
            
            # Обновляем весь пакет монет одним запросом к API с повторными попытками
            try:
                self.update_coins_package_with_retry(batch_coins, progress, task_id)
                print(f"✅ Пакет {i//batch_size + 1} успешно обновлен")
            except Exception as e:
                print(f"❌ Ошибка при обновлении пакета {i//batch_size + 1}: {str(e)}")
                # Если пакет не удался, обновляем монеты по одной
                print(f"🔄 Переключаемся на поштучное обновление для пакета {i//batch_size + 1}")
                self.update_coins_in_batch_fallback(batch_coins, progress, task_id)
            
            # Пауза между пакетами (кроме последнего)
            if i + batch_size < len(coin_ids):
                print(f"⏳ Пауза {delay_between_batches} секунд перед следующим пакетом...")
                time.sleep(delay_between_batches)
            
            batch_end_time = time.time()
            batch_duration = batch_end_time - batch_start_time
            print(f"📊 Пакет {i//batch_size + 1} завершен за {batch_duration:.2f} секунд")

    def update_coins_package_from_api(self, coin_ids, progress, task_id):
        """Обновляет пакет монет одним запросом к API CoinGecko"""
        try:
            # API ключ
            api_key = os.getenv('COINGECKO_API_KEY')
            
            # Базовый URL API
            base_url = 'https://api.coingecko.com/api/v3/simple/price'
            
            # Параметры запроса - передаем все coin_ids в одном запросе
            params = {
                'vs_currencies': 'usd',
                'include_market_cap': 'true',
                'include_24hr_vol': 'true',
                'include_24hr_change': 'true',
                'include_last_updated_at': 'true',
                'precision': 'full',
                'ids': ','.join(coin_ids)  # Объединяем все ID через запятую
            }
            
            # Заголовки
            headers = {
                'x_cg_demo_api_key': api_key
            }
            
            print(f"🚀 Отправляем запрос для {len(coin_ids)} монет: {', '.join(coin_ids[:5])}{'...' if len(coin_ids) > 5 else ''}")
            
            # Выполняем запрос к API с увеличенным timeout
            response = requests.get(
                base_url, 
                params=params, 
                headers=headers, 
                timeout=120  # Увеличиваем timeout для больших пакетов
            )
            
            # Обрабатываем различные HTTP статусы
            if response.status_code == 429:
                # Превышен лимит запросов
                retry_after = response.headers.get('Retry-After', 30)
                raise Exception(f"Rate limit exceeded (429). Retry after {retry_after} seconds")
            
            elif response.status_code == 403:
                # Ошибка авторизации
                raise Exception(f"API key error (403): {response.text}")
            
            elif response.status_code == 404:
                # Монета не найдена
                raise Exception(f"Some coins not found in API (404)")
            
            elif response.status_code >= 500:
                # Ошибка сервера
                raise Exception(f"Server error ({response.status_code}): {response.text}")
            
            elif response.status_code != 200:
                # Другие HTTP ошибки
                raise Exception(f"HTTP error {response.status_code}: {response.text}")
            
            # Парсим JSON ответ
            try:
                data = response.json()
            except json.JSONDecodeError as e:
                raise Exception(f"Invalid JSON response: {str(e)}")
            
            # Обновляем все монеты из ответа
            updated_count = 0
            for coin_id in coin_ids:
                try:
                    if coin_id in data:
                        # Обновляем прогресс
                        progress['current_coin'] = coin_id
                        progress['processed_coins'] += 1
                        progress['progress_percentage'] = round((progress['processed_coins'] / progress['total_coins']) * 100, 2)
                        progress['last_update'] = timezone.now()
                        
                        # Обновляем оценку времени завершения
                        if progress['start_time']:
                            progress['estimated_completion'] = self.estimate_completion_time(
                                progress['total_coins'], 
                                progress['processed_coins'], 
                                progress['start_time']
                            )
                        
                        update_progress[task_id] = progress
                        
                        # Обновляем данные монеты
                        coin_data = data[coin_id]
                        self.update_coin_from_data(coin_id, coin_data)
                        progress['updated_coins'] += 1
                        updated_count += 1
                    else:
                        # Монета не найдена в API
                        progress['failed_coins'] += 1
                        progress['processed_coins'] += 1
                        error_msg = f"Coin {coin_id} not found in API response"
                        progress['errors'].append(error_msg)
                        print(f"⚠️ {error_msg}")
                        
                except Exception as e:
                    progress['failed_coins'] += 1
                    progress['processed_coins'] += 1
                    error_msg = f"Ошибка обновления {coin_id}: {str(e)}"
                    progress['errors'].append(error_msg)
                    print(f"❌ {error_msg}")
                
                # Обновляем прогресс
                update_progress[task_id] = progress
            
            print(f"✅ Пакет обновлен: {updated_count} из {len(coin_ids)} монет успешно")
            
        except Exception as e:
            raise Exception(f"Package update error: {str(e)}")

    def update_coin_from_data(self, coin_id, coin_data):
        """Обновляет монету из полученных данных API"""
        try:
            # Получаем монету из базы
            coin = Coins.objects.get(coin_id=coin_id)
            
            # Безопасно обновляем поля
            updated_fields = []
            
            if 'usd' in coin_data:
                price = self.safe_decimal_conversion(coin_data['usd'])
                if price is not None:
                    coin.price = price
                    updated_fields.append('price')
            
            if 'usd_24h_vol' in coin_data:
                vol = self.safe_decimal_conversion(coin_data['usd_24h_vol'])
                if vol is not None:
                    coin.vol = vol
                    updated_fields.append('volume')
            
            if 'usd_24h_change' in coin_data:
                change = self.safe_decimal_conversion(coin_data['usd_24h_change'])
                if change is not None:
                    coin.change = change
                    updated_fields.append('change')
            
            if 'last_updated_at' in coin_data:
                # Конвертируем timestamp в datetime
                timestamp = coin_data['last_updated_at']
                if timestamp:
                    try:
                        coin.last_update = datetime.fromtimestamp(timestamp)
                        updated_fields.append('last_update')
                    except (ValueError, OSError):
                        # Если не удалось конвертировать timestamp, используем текущее время
                        coin.last_update = timezone.now()
                        updated_fields.append('last_update')
            
            # Сохраняем изменения
            coin.save()
            
            if updated_fields:
                print(f"✅ {coin_id} обновлен: {', '.join(updated_fields)}")
            else:
                print(f"⚠️ {coin_id}: нет данных для обновления")
                
        except Coins.DoesNotExist:
            raise Exception(f"Coin {coin_id} not found in database")
        except Exception as e:
            raise Exception(f"Update error for {coin_id}: {str(e)}")

    def update_coins_in_batch_fallback(self, coin_ids, progress, task_id):
        """Fallback метод для поштучного обновления монет если пакетный запрос не удался"""
        print(f"🔄 Fallback: обновляем {len(coin_ids)} монет по одной...")
        for coin_id in coin_ids:
            try:
                # Обновляем прогресс
                progress['current_coin'] = coin_id
                progress['processed_coins'] += 1
                progress['progress_percentage'] = round((progress['processed_coins'] / progress['total_coins']) * 100, 2)
                progress['last_update'] = timezone.now()
                
                # Обновляем оценку времени завершения
                if progress['start_time']:
                    progress['estimated_completion'] = self.estimate_completion_time(
                        progress['total_coins'], 
                        progress['processed_coins'], 
                        progress['start_time']
                    )
                
                update_progress[task_id] = progress
                
                # Обновляем данные монеты с повторными попытками
                self.update_coin_data_with_retry(coin_id)
                progress['updated_coins'] += 1
                
            except Exception as e:
                progress['failed_coins'] += 1
                error_msg = f"Ошибка обновления {coin_id}: {str(e)}"
                progress['errors'].append(error_msg)
                print(f"❌ {error_msg}")
            
            # Обновляем прогресс
            update_progress[task_id] = progress

    def update_coins_package_with_retry(self, coin_ids, progress, task_id, max_retries=3):
        """Обновляет пакет монет с повторными попытками при превышении лимита запросов"""
        for attempt in range(max_retries):
            try:
                return self.update_coins_package_from_api(coin_ids, progress, task_id)
                
            except Exception as e:
                error_msg = str(e)
                
                # Проверяем, является ли ошибка превышением лимита запросов
                if "Rate limit exceeded" in error_msg or "429" in error_msg:
                    if attempt < max_retries - 1:
                        retry_delay = (attempt + 1) * 30  # Увеличиваем задержку с каждой попыткой
                        print(f"⚠️ Превышен лимит запросов для пакета. Попытка {attempt + 1}/{max_retries}. Ожидание {retry_delay} секунд...")
                        time.sleep(retry_delay)
                        continue
                    else:
                        raise Exception(f"Превышен лимит запросов после {max_retries} попыток для пакета")
                else:
                    # Если это не ошибка лимита, не повторяем
                    raise e
        
        # Если все попытки исчерпаны
        raise Exception(f"Не удалось обновить пакет после {max_retries} попыток")

    def update_coins_in_batch(self, coin_ids, progress, task_id):
        """Legacy метод - теперь используется как fallback"""
        return self.update_coins_in_batch_fallback(coin_ids, progress, task_id)

    def update_coin_data_with_retry(self, coin_id, max_retries=3):
        """Обновляет данные монеты с повторными попытками при превышении лимита запросов"""
        for attempt in range(max_retries):
            try:
                return self.update_coin_data_from_api(coin_id)
                
            except Exception as e:
                error_msg = str(e)
                
                # Проверяем, является ли ошибка превышением лимита запросов
                if "Rate limit exceeded" in error_msg or "429" in error_msg:
                    if attempt < max_retries - 1:
                        retry_delay = (attempt + 1) * 30  # Увеличиваем задержку с каждой попыткой
                        print(f"⚠️ Превышен лимит запросов для {coin_id}. Попытка {attempt + 1}/{max_retries}. Ожидание {retry_delay} секунд...")
                        time.sleep(retry_delay)
                        continue
                    else:
                        raise Exception(f"Превышен лимит запросов после {max_retries} попыток для {coin_id}")
                else:
                    # Если это не ошибка лимита, не повторяем
                    raise e
        
        # Если все попытки исчерпаны
        raise Exception(f"Не удалось обновить {coin_id} после {max_retries} попыток")

    @action(detail=False, methods=['post'])
    def update_all(self, request):
        """
        Запуск обновления состояния всех монет
        """
        try:
            # Создаем уникальный ID задачи
            task_id = str(uuid.uuid4())
            
            # Инициализируем прогресс
            update_progress[task_id] = {
                'task_id': task_id,
                'status': 'running',
                'progress_percentage': 0.0,
                'total_coins': Coins.objects.count(),
                'processed_coins': 0,
                'updated_coins': 0,
                'failed_coins': 0,
                'start_time': timezone.now(),
                'estimated_completion': None,
                'current_coin': '',
                'errors': [],
                'last_update': timezone.now()
            }
            
            # Запускаем обновление в отдельном потоке
            thread = threading.Thread(
                target=self._update_all_coins_background,
                args=(task_id,)
            )
            thread.daemon = True
            thread.start()
            
            return Response({
                'success': True,
                'task_id': task_id,
                'message': 'Обновление всех монет запущено',
                'status': 'started'
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def update_progress(self, request):
        """
        Получение прогресса обновления
        """
        try:
            task_id = request.query_params.get('task_id')
            
            if not task_id:
                return Response({
                    'success': False,
                    'error': 'task_id обязателен'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if task_id not in update_progress:
                return Response({
                    'success': False,
                    'error': 'Задача не найдена'
                }, status=status.HTTP_404_NOT_FOUND)
            
            progress = update_progress[task_id]
            serializer = CoinsUpdateProgressSerializer(progress)
            
            return Response({
                'success': True,
                'data': serializer.data
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['get'])
    def update_status(self, request):
        """
        Получение статуса обновления конкретной монеты
        """
        try:
            coin_id = request.query_params.get('coin_id')
            
            if not coin_id:
                return Response({
                    'success': False,
                    'error': 'coin_id обязателен'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            try:
                coin = Coins.objects.get(coin_id=coin_id)
            except Coins.DoesNotExist:
                return Response({
                    'success': False,
                    'error': 'Монета не найдена'
                }, status=status.HTTP_404_NOT_FOUND)
            
            # Определяем качество данных
            data_fields = [coin.price, coin.vol, coin.change]
            filled_fields = sum(1 for field in data_fields if field is not None)
            data_quality = "excellent" if filled_fields == 3 else "good" if filled_fields == 2 else "poor"
            
            # Определяем частоту обновления (примерно)
            if coin.last_update:
                time_diff = timezone.now() - coin.last_update
                if time_diff.total_seconds() < 3600:  # 1 час
                    update_frequency = "high"
                elif time_diff.total_seconds() < 86400:  # 1 день
                    update_frequency = "medium"
                else:
                    update_frequency = "low"
            else:
                update_frequency = "unknown"
            
            status_data = {
                'coin_id': coin.coin_id,
                'symbol': coin.symbol,
                'name': coin.name,
                'status': 'active' if coin.price is not None else 'inactive',
                'last_update_attempt': coin.last_update,
                'last_successful_update': coin.last_update if coin.price is not None else None,
                'update_frequency': update_frequency,
                'next_update': coin.last_update + timezone.timedelta(hours=1) if coin.last_update else None,
                'error_count': 0,  # Можно добавить поле в модель для отслеживания ошибок
                'last_error': '',
                'data_quality': data_quality
            }
            
            serializer = CoinsUpdateStatusSerializer(status_data)
            
            return Response({
                'success': True,
                'data': serializer.data
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def update_specific(self, request):
        """
        Обновление состояния конкретных монет
        """
        try:
            # Получаем данные из request.data или request.POST
            if hasattr(request, 'data'):
                data = request.data
            else:
                data = request.POST
            
            serializer = CoinsBulkUpdateStatusSerializer(data=data)
            if not serializer.is_valid():
                return Response({
                    'success': False,
                    'error': serializer.errors
                }, status=status.HTTP_400_BAD_REQUEST)
            
            validated_data = serializer.validated_data
            coin_ids = validated_data['coin_ids']
            update_type = validated_data['update_type']
            priority = validated_data['priority']
            force_update = validated_data['force_update']
            
            # Создаем задачу для обновления конкретных монет
            task_id = str(uuid.uuid4())
            
            update_progress[task_id] = {
                'task_id': task_id,
                'status': 'running',
                'progress_percentage': 0.0,
                'total_coins': len(coin_ids),
                'processed_coins': 0,
                'updated_coins': 0,
                'failed_coins': 0,
                'start_time': timezone.now(),
                'estimated_completion': None,
                'current_coin': '',
                'errors': [],
                'last_update': timezone.now()
            }
            
            # Запускаем обновление в отдельном потоке
            thread = threading.Thread(
                target=self._update_specific_coins_background,
                args=(task_id, coin_ids, update_type, priority, force_update)
            )
            thread.daemon = True
            thread.start()
            
            return Response({
                'success': True,
                'task_id': task_id,
                'message': f'Обновление {len(coin_ids)} монет запущено',
                'status': 'started',
                'update_type': update_type,
                'priority': priority
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _update_all_coins_background(self, task_id):
        """
        Фоновая задача для обновления всех монет с улучшенным логированием
        """
        try:
            progress = update_progress[task_id]
            coins = Coins.objects.all()
            total_coins = coins.count()
            
            print(f"🚀 Запуск обновления {total_coins} монет (Task ID: {task_id})")
            
            # Получаем список всех coin_id
            coin_ids = list(coins.values_list('coin_id', flat=True))
            
            # Обновляем прогресс
            progress['total_coins'] = total_coins
            update_progress[task_id] = progress
            
            start_time = time.time()
            
            # Обновляем монеты пакетами
            self.update_coins_batch(coin_ids, progress, task_id)
            
            # Завершаем задачу
            end_time = time.time()
            total_duration = end_time - start_time
            
            progress['status'] = 'completed'
            progress['progress_percentage'] = 100.0
            progress['current_coin'] = ''
            progress['estimated_completion'] = timezone.now()
            progress['last_update'] = timezone.now()
            update_progress[task_id] = progress
            
            print(f"✅ Обновление завершено за {total_duration:.2f} секунд")
            print(f"📊 Результаты: {progress['updated_coins']} обновлено, {progress['failed_coins']} ошибок")
            
        except Exception as e:
            error_msg = f"Критическая ошибка в фоновой задаче: {str(e)}"
            print(f"❌ {error_msg}")
            progress['status'] = 'failed'
            progress['errors'].append(error_msg)
            progress['last_update'] = timezone.now()
            update_progress[task_id] = progress

    def _update_specific_coins_background(self, task_id, coin_ids, update_type, priority, force_update):
        """
        Фоновая задача для обновления конкретных монет с улучшенным логированием
        """
        try:
            progress = update_progress[task_id]
            
            print(f"🚀 Запуск обновления {len(coin_ids)} конкретных монет (Task ID: {task_id})")
            print(f"📋 Тип обновления: {update_type}, Приоритет: {priority}")
            
            start_time = time.time()
            
            # Обновляем монеты пакетами
            self.update_coins_batch(coin_ids, progress, task_id)
            
            # Завершаем задачу
            end_time = time.time()
            total_duration = end_time - start_time
            
            progress['status'] = 'completed'
            progress['progress_percentage'] = 100.0
            progress['current_coin'] = ''
            progress['estimated_completion'] = timezone.now()
            progress['last_update'] = timezone.now()
            update_progress[task_id] = progress
            
            print(f"✅ Обновление конкретных монет завершено за {total_duration:.2f} секунд")
            print(f"📊 Результаты: {progress['updated_coins']} обновлено, {progress['failed_coins']} ошибок")
            
        except Exception as e:
            error_msg = f"Критическая ошибка в фоновой задаче: {str(e)}"
            print(f"❌ {error_msg}")
            progress['status'] = 'failed'
            progress['errors'].append(error_msg)
            progress['last_update'] = timezone.now()
            update_progress[task_id] = progress

    def estimate_completion_time(self, total_coins, processed_coins, start_time):
        """Оценивает время завершения задачи на основе текущего прогресса"""
        if processed_coins == 0:
            return None
        
        elapsed_time = time.time() - start_time.timestamp()
        coins_per_second = processed_coins / elapsed_time
        remaining_coins = total_coins - processed_coins
        estimated_seconds = remaining_coins / coins_per_second
        
        return timezone.now() + timezone.timedelta(seconds=estimated_seconds)

    @action(detail=False, methods=['get'])
    def active_tasks(self, request):
        """
        Получение списка всех активных задач обновления
        """
        try:
            active_tasks = []
            
            for task_id, progress in update_progress.items():
                if progress['status'] in ['running', 'pending']:
                    active_tasks.append({
                        'task_id': task_id,
                        'status': progress['status'],
                        'progress_percentage': progress['progress_percentage'],
                        'total_coins': progress['total_coins'],
                        'processed_coins': progress['processed_coins'],
                        'start_time': progress['start_time'],
                        'current_coin': progress['current_coin']
                    })
            
            return Response({
                'success': True,
                'data': {
                    'active_tasks_count': len(active_tasks),
                    'tasks': active_tasks
                }
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def cancel_task(self, request):
        """
        Отмена задачи обновления
        """
        try:
            task_id = request.data.get('task_id')
            
            if not task_id:
                return Response({
                    'success': False,
                    'error': 'task_id обязателен'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            if task_id not in update_progress:
                return Response({
                    'success': False,
                    'error': 'Задача не найдена'
                }, status=status.HTTP_404_NOT_FOUND)
            
            progress = update_progress[task_id]
            
            if progress['status'] not in ['running', 'pending']:
                return Response({
                    'success': False,
                    'error': 'Задача уже завершена или отменена'
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Отменяем задачу
            progress['status'] = 'cancelled'
            progress['current_coin'] = ''
            progress['last_update'] = timezone.now()
            update_progress[task_id] = progress
            
            return Response({
                'success': True,
                'message': 'Задача отменена',
                'task_id': task_id
            })
            
        except Exception as e:
            return Response({
                'success': False,
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ProfileCoinViewSet(viewsets.ModelViewSet):
    """
    ViewSet для управления связями профилей и монет.
    Позволяет пользователям добавлять монеты в избранное или портфель.
    """
    serializer_class = ProfileCoinSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """
        Пользователи видят только свои связи с монетами
        """
        user = self.request.user
        if user.is_staff:
            return ProfileCoin.objects.all().select_related('profile__user', 'coin')
        return ProfileCoin.objects.filter(profile__user=user).select_related('profile__user', 'coin')
    
    def get_serializer_class(self):
        """
        Используем разные сериализаторы для создания и обновления
        """
        if self.action == 'create':
            return ProfileCoinCreateSerializer
        return ProfileCoinSerializer
    
    def perform_create(self, serializer):
        """
        При создании автоматически устанавливаем профиль текущего пользователя
        """
        if isinstance(serializer, ProfileCoinCreateSerializer):
            # Для ProfileCoinCreateSerializer профиль уже указан в данных
            serializer.save()
        else:
            # Для обычного сериализатора устанавливаем профиль автоматически
            profile = Profile.objects.get(user=self.request.user)
            serializer.save(profile=profile)
    
    def perform_update(self, serializer):
        """
        При обновлении проверяем права доступа
        """
        instance = serializer.instance
        if not self.request.user.is_staff and instance.profile.user != self.request.user:
            raise PermissionError("Вы можете редактировать только свои связи с монетами")
        serializer.save()
    
    def perform_destroy(self, instance):
        """
        При удалении проверяем права доступа
        """
        if not self.request.user.is_staff and instance.profile.user != self.request.user:
            raise PermissionError("Вы можете удалить только свои связи с монетами")
        instance.delete()
    
    @action(detail=False, methods=['get'])
    def my_coins(self, request):
        """
        Получить все монеты текущего пользователя
        """
        profile = Profile.objects.get(user=request.user)
        profile_coins = ProfileCoin.objects.filter(profile=profile).select_related('coin')
        
        # Пагинация
        page = self.paginate_queryset(profile_coins)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(profile_coins, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def favorites(self, request):
        """
        Получить избранные монеты текущего пользователя
        """
        profile = Profile.objects.get(user=request.user)
        favorites = ProfileCoin.objects.filter(
            profile=profile, 
            is_favorite=True
        ).select_related('coin')
        
        # Пагинация
        page = self.paginate_queryset(favorites)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(favorites, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def toggle_favorite(self, request, pk=None):
        """
        Переключить статус избранного для монеты
        """
        instance = self.get_object()
        
        # Проверяем права доступа
        if not request.user.is_staff and instance.profile.user != request.user:
            return Response(
                {'error': 'У вас нет прав для изменения этой записи'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        instance.is_favorite = not instance.is_favorite
        instance.save()
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
