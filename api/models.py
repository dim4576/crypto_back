from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(max_length=500, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username}'s profile"

class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title

class Coins(models.Model):
    coin_id = models.CharField(max_length=100, unique=True)
    symbol = models.CharField(max_length=100)
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    vol = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    change = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    last_update = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Coin'
        verbose_name_plural = 'Coins'
        ordering = ['symbol']
    
    def __str__(self):
        return f"{self.symbol} - {self.name}"

class ProfileCoin(models.Model):
    """
    Модель для связи профилей пользователей и монет.
    Позволяет пользователям добавлять монеты в избранное или портфель.
    """
    profile = models.ForeignKey(Profile, on_delete=models.CASCADE, related_name='profile_coins')
    coin = models.ForeignKey(Coins, on_delete=models.CASCADE, related_name='profile_coins')
    added_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(max_length=1000, blank=True, help_text="Заметки пользователя о монете")
    is_favorite = models.BooleanField(default=False, help_text="Отметить как избранную")
    
    class Meta:
        verbose_name = 'Profile Coin'
        verbose_name_plural = 'Profile Coins'
        ordering = ['-added_at']
        # Уникальное сочетание профиля и монеты
        unique_together = ['profile', 'coin']
        # Индексы для быстрого поиска
        indexes = [
            models.Index(fields=['profile', 'coin']),
            models.Index(fields=['profile', 'is_favorite']),
            models.Index(fields=['added_at']),
        ]
    
    def __str__(self):
        return f"{self.profile.user.username} - {self.coin.symbol}"
    
    def save(self, *args, **kwargs):
        """Дополнительная логика при сохранении"""
        super().save(*args, **kwargs)
    
    @property
    def user_username(self):
        """Возвращает имя пользователя для удобства"""
        return self.profile.user.username
    
    @property
    def coin_symbol(self):
        """Возвращает символ монеты для удобства"""
        return self.coin.symbol
    
    @property
    def coin_name(self):
        """Возвращает название монеты для удобства"""
        return self.coin.name
