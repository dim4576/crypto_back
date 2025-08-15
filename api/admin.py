from django.contrib import admin
from .models import Profile, Post, Coins, ProfileCoin

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'bio', 'birth_date', 'avatar')
    list_filter = ('birth_date',)
    search_fields = ('user__username', 'user__email', 'bio')
    readonly_fields = ('user',)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'bio')
        }),
        ('Личная информация', {
            'fields': ('birth_date', 'avatar'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_at', 'updated_at', 'is_published')
    list_filter = ('is_published', 'created_at', 'author')
    search_fields = ('title', 'content', 'author__username')
    readonly_fields = ('created_at', 'updated_at')
    list_editable = ('is_published',)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'content', 'author')
        }),
        ('Статус', {
            'fields': ('is_published',)
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('author')

@admin.register(Coins)
class CoinsAdmin(admin.ModelAdmin):
    list_display = ('coin_id', 'symbol', 'name', 'price', 'vol', 'change', 'last_update')
    list_filter = ('last_update',)
    search_fields = ('coin_id', 'symbol', 'name')
    readonly_fields = ('last_update',)
    list_editable = ('price', 'vol', 'change')
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('coin_id', 'symbol', 'name')
        }),
        ('Финансовые данные', {
            'fields': ('price', 'vol', 'change'),
            'classes': ('collapse',)
        }),
        ('Временные метки', {
            'fields': ('last_update',),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request)

@admin.register(ProfileCoin)
class ProfileCoinAdmin(admin.ModelAdmin):
    list_display = ('profile', 'coin', 'added_at', 'is_favorite', 'user_username', 'coin_symbol')
    list_filter = ('is_favorite', 'added_at', 'profile__user__username')
    search_fields = ('profile__user__username', 'coin__symbol', 'coin__name', 'notes')
    readonly_fields = ('added_at', 'user_username', 'coin_symbol', 'coin_name')
    list_editable = ('is_favorite',)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('profile', 'coin')
        }),
        ('Детали', {
            'fields': ('notes', 'is_favorite')
        }),
        ('Временные метки', {
            'fields': ('added_at',),
            'classes': ('collapse',)
        }),
        ('Дополнительная информация', {
            'fields': ('user_username', 'coin_symbol', 'coin_name'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile__user', 'coin')
    
    def user_username(self, obj):
        return obj.user_username
    user_username.short_description = 'Пользователь'
    
    def coin_symbol(self, obj):
        return obj.coin_symbol
    coin_symbol.short_description = 'Символ монеты'
    
    def coin_name(self, obj):
        return obj.coin_name
    coin_name.short_description = 'Название монеты'
