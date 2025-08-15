from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    AuthViewSet, UserViewSet, ProfileViewSet, PostViewSet, HealthViewSet,
    CoinsViewSet, ProfileCoinViewSet
)

router = DefaultRouter()
router.register(r'auth', AuthViewSet, basename='auth')
router.register(r'users', UserViewSet, basename='user')
router.register(r'profiles', ProfileViewSet, basename='profile')
router.register(r'posts', PostViewSet, basename='post')
router.register(r'coins', CoinsViewSet, basename='coin')
router.register(r'profile-coins', ProfileCoinViewSet, basename='profile-coin')

urlpatterns = [
    path('', include(router.urls)),
    path('health/', HealthViewSet.as_view({'get': 'health'}), name='health'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] 