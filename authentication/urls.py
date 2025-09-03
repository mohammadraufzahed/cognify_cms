from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.utils import extend_schema
from .views import RegisterView

TokenObtainPairView = extend_schema(tags=["Authentication"])(TokenObtainPairView)
TokenRefreshView = extend_schema(tags=["Authentication"])(TokenRefreshView)

urlpatterns = [
    path("register", RegisterView.as_view(), name="register"),
    path("login", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("refresh", TokenRefreshView.as_view(), name="token_refresh"),
]
