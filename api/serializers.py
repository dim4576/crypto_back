import base64
import os
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile, Post, Coins, ProfileCoin

class UserSerializer(serializers.ModelSerializer):
    is_admin = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 'is_admin')
        read_only_fields = ('id', 'is_admin')
        extra_kwargs = {
            'username': {'required': False},
            'email': {'required': False},
            'first_name': {'required': False},
            'last_name': {'required': False}
        }
    
    def get_is_admin(self, obj):
        """Возвращает True, если пользователь является администратором"""
        return obj.is_staff or obj.is_superuser
    
    def validate_username(self, value):
        """
        Проверяем уникальность username при обновлении
        """
        if value:
            user = self.instance
            if User.objects.exclude(pk=user.pk).filter(username=value).exists():
                raise serializers.ValidationError("Пользователь с таким именем уже существует")
        return value
    
    def validate_email(self, value):
        """
        Проверяем уникальность email при обновлении
        """
        if value:
            user = self.instance
            if User.objects.exclude(pk=user.pk).filter(email=value).exists():
                raise serializers.ValidationError("Пользователь с таким email уже существует")
        return value
    
    def update(self, instance, validated_data):
        """
        Обновляем только переданные поля
        """
        for attr, value in validated_data.items():
            if value is not None:
                setattr(instance, attr, value)
        instance.save()
        return instance

class UserPasswordUpdateSerializer(serializers.Serializer):
    """
    Сериализатор для обновления пароля пользователя
    """
    current_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True, min_length=8)
    confirm_password = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        """
        Проверяем совпадение нового пароля и подтверждения
        """
        if attrs['new_password'] != attrs['confirm_password']:
            raise serializers.ValidationError("Новый пароль и подтверждение не совпадают")
        return attrs
    
    def validate_current_password(self, value):
        """
        Проверяем текущий пароль
        """
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Неверный текущий пароль")
        return value
    
    def save(self, **kwargs):
        """
        Обновляем пароль пользователя
        """
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user

class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    avatar_base64 = serializers.SerializerMethodField()
    is_admin = serializers.SerializerMethodField()
    
    class Meta:
        model = Profile
        fields = ('id', 'user', 'bio', 'birth_date', 'avatar', 'avatar_base64', 'is_admin')
    
    def get_is_admin(self, obj):
        """Возвращает True, если пользователь является администратором"""
        return obj.user.is_staff or obj.user.is_superuser if obj.user else False
    
    def get_avatar_base64(self, obj):
        """
        Возвращает аватар в формате base64, если он существует
        """
        if obj.avatar:
            try:
                # Используем path Django для получения полного пути
                file_path = obj.avatar.path
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as image_file:
                        encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
                        # Определяем MIME тип на основе расширения файла
                        file_extension = os.path.splitext(obj.avatar.name)[1].lower()
                        mime_type = {
                            '.jpg': 'image/jpeg',
                            '.jpeg': 'image/jpeg',
                            '.png': 'image/png',
                            '.gif': 'image/gif',
                            '.bmp': 'image/bmp',
                            '.webp': 'image/webp'
                        }.get(file_extension, 'image/jpeg')
                        
                        return f"data:{mime_type};base64,{encoded_string}"
                else:
                    print(f"Файл не найден: {file_path}")
                    return None
            except Exception as e:
                print(f"Ошибка при чтении файла: {e}")
                return None
        return None

class PostSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    
    class Meta:
        model = Post
        fields = ('id', 'author', 'title', 'content', 'created_at', 'updated_at', 'is_published')
        read_only_fields = ('id', 'author', 'created_at', 'updated_at')

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password', 'first_name', 'last_name')
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class CoinsSerializer(serializers.ModelSerializer):
    """Сериализатор для модели Coins"""
    
    class Meta:
        model = Coins
        fields = ('id', 'coin_id', 'symbol', 'name', 'price', 'vol', 'change', 'last_update')
        read_only_fields = ('id', 'last_update')

class CoinsListSerializer(serializers.ModelSerializer):
    """Сериализатор для списка монет с дополнительными полями"""
    
    class Meta:
        model = Coins
        fields = ('id', 'coin_id', 'symbol', 'name', 'price', 'vol', 'change', 'last_update')

class CoinsSearchSerializer(serializers.ModelSerializer):
    """Сериализатор для поиска монет"""
    
    class Meta:
        model = Coins
        fields = ('id', 'coin_id', 'symbol', 'name', 'price', 'vol', 'change', 'last_update')

class CoinsBulkUpdateSerializer(serializers.Serializer):
    """Сериализатор для массового обновления монет"""
    coin_id = serializers.CharField(max_length=100)
    symbol = serializers.CharField(max_length=100, required=False, allow_blank=True)
    name = serializers.CharField(max_length=200, required=False, allow_blank=True)
    price = serializers.DecimalField(max_digits=20, decimal_places=8, required=False, allow_null=True)
    vol = serializers.DecimalField(max_digits=20, decimal_places=8, required=False, allow_null=True)
    change = serializers.DecimalField(max_digits=20, decimal_places=8, required=False, allow_null=True)

class CoinsStatisticsSerializer(serializers.Serializer):
    """Сериализатор для статистики монет"""
    total_coins = serializers.IntegerField()
    price_statistics = serializers.DictField()
    volume_statistics = serializers.DictField()
    change_statistics = serializers.DictField()
    top_by_price = serializers.ListField()
    top_by_volume = serializers.ListField()
    top_by_change = serializers.ListField()

class CoinsHealthSerializer(serializers.Serializer):
    """Сериализатор для проверки здоровья данных о монетах"""
    status = serializers.CharField()
    total_coins = serializers.IntegerField()
    coins_with_all_data = serializers.IntegerField()
    quality_percentage = serializers.FloatField()
    latest_update = serializers.DateTimeField(allow_null=True)
    timestamp = serializers.DateTimeField()

class CoinsUpdateProgressSerializer(serializers.Serializer):
    """Сериализатор для отслеживания прогресса обновления"""
    task_id = serializers.CharField()
    status = serializers.CharField()
    progress_percentage = serializers.FloatField()
    total_coins = serializers.IntegerField()
    processed_coins = serializers.IntegerField()
    updated_coins = serializers.IntegerField()
    failed_coins = serializers.IntegerField()
    start_time = serializers.DateTimeField()
    estimated_completion = serializers.DateTimeField(allow_null=True)
    current_coin = serializers.CharField(allow_blank=True)
    errors = serializers.ListField(child=serializers.CharField(), required=False)
    last_update = serializers.DateTimeField()

class CoinsUpdateStatusSerializer(serializers.Serializer):
    """Сериализатор для статуса обновления конкретной монеты"""
    coin_id = serializers.CharField()
    symbol = serializers.CharField()
    name = serializers.CharField()
    status = serializers.CharField()
    last_update_attempt = serializers.DateTimeField()
    last_successful_update = serializers.DateTimeField(allow_null=True)
    update_frequency = serializers.CharField()
    next_update = serializers.DateTimeField(allow_null=True)
    error_count = serializers.IntegerField()
    last_error = serializers.CharField(allow_blank=True)
    data_quality = serializers.CharField()

class CoinsBulkUpdateStatusSerializer(serializers.Serializer):
    """Сериализатор для массового обновления статуса монет"""
    coin_ids = serializers.ListField(child=serializers.CharField())
    update_type = serializers.CharField()  # 'price', 'volume', 'change', 'all'
    priority = serializers.CharField()  # 'low', 'normal', 'high', 'urgent'
    force_update = serializers.BooleanField(default=False) 

class ProfileCoinSerializer(serializers.ModelSerializer):
    """Сериализатор для связи профиля и монеты"""
    profile = ProfileSerializer(read_only=True)
    coin = CoinsSerializer(read_only=True)
    user_username = serializers.SerializerMethodField()
    coin_symbol = serializers.SerializerMethodField()
    coin_name = serializers.SerializerMethodField()
    is_admin = serializers.SerializerMethodField()
    
    class Meta:
        model = ProfileCoin
        fields = ('id', 'profile', 'coin', 'added_at', 'notes', 'is_favorite', 
                 'user_username', 'coin_symbol', 'coin_name', 'is_admin')
        read_only_fields = ('id', 'added_at', 'user_username', 'coin_symbol', 'coin_name', 'is_admin')
    
    def get_is_admin(self, obj):
        """Возвращает True, если пользователь является администратором"""
        return obj.profile.user.is_staff or obj.profile.user.is_superuser if obj.profile and obj.profile.user else False
    
    def get_user_username(self, obj):
        """Возвращает имя пользователя"""
        return obj.profile.user.username if obj.profile and obj.profile.user else None
    
    def get_coin_symbol(self, obj):
        """Возвращает символ монеты"""
        return obj.coin.symbol if obj.coin else None
    
    def get_coin_name(self, obj):
        """Возвращает название монеты"""
        return obj.coin.name if obj.coin else None
    
    def validate(self, attrs):
        """
        Проверяем уникальность сочетания профиля и монеты
        """
        profile = attrs.get('profile')
        coin = attrs.get('coin')
        
        if profile and coin:
            # Проверяем, не существует ли уже такая связь
            existing = ProfileCoin.objects.filter(profile=profile, coin=coin)
            if self.instance:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                raise serializers.ValidationError(
                    "Эта монета уже добавлена в профиль пользователя"
                )
        
        return attrs

class ProfileCoinCreateSerializer(serializers.ModelSerializer):
    """Сериализатор для создания связи профиля и монеты"""
    profile_id = serializers.IntegerField(write_only=True)
    coin_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = ProfileCoin
        fields = ('profile_id', 'coin_id', 'notes', 'is_favorite')
    
    def create(self, validated_data):
        """
        Создаем связь профиля и монеты
        """
        profile_id = validated_data.pop('profile_id')
        coin_id = validated_data.pop('coin_id')
        
        try:
            profile = Profile.objects.get(id=profile_id)
            coin = Coins.objects.get(id=coin_id)
        except (Profile.DoesNotExist, Coins.DoesNotExist):
            raise serializers.ValidationError("Профиль или монета не найдены")
        
        # Проверяем уникальность
        if ProfileCoin.objects.filter(profile=profile, coin=coin).exists():
            raise serializers.ValidationError(
                "Эта монета уже добавлена в профиль пользователя"
            )
        
        return ProfileCoin.objects.create(
            profile=profile,
            coin=coin,
            **validated_data
        ) 

class CurrentUserSerializer(serializers.ModelSerializer):
    """Сериализатор для получения информации о текущем пользователе"""
    is_admin = serializers.SerializerMethodField()
    is_superuser = serializers.BooleanField(read_only=True)
    is_staff = serializers.BooleanField(read_only=True)
    date_joined = serializers.DateTimeField(read_only=True)
    last_login = serializers.DateTimeField(read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'first_name', 'last_name', 
                 'is_admin', 'is_superuser', 'is_staff', 'date_joined', 'last_login')
        read_only_fields = ('id', 'is_admin', 'is_superuser', 'is_staff', 'date_joined', 'last_login')
    
    def get_is_admin(self, obj):
        """Возвращает True, если пользователь является администратором"""
        return obj.is_staff or obj.is_superuser 