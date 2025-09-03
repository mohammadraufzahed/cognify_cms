from typing import Any
from django.contrib.auth.models import User
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.serializers import BaseSerializer
from drf_spectacular.utils import extend_schema

from .serializers import RegisterSerializer, RegisterResponseSerializer


@extend_schema(tags=["Authentication"], responses={201: RegisterResponseSerializer})
class RegisterView(generics.CreateAPIView[User, BaseSerializer[User]]):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]

    def create(
        self, request: Request, *args: Any, **kwargs: Any
    ) -> Response[RegisterResponseSerializer]:
        serializer: RegisterSerializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user: User = serializer.save()

        refresh: RefreshToken = RefreshToken.for_user(user)
        access_token: str = str(refresh.access_token)
        refresh_token: str = str(refresh)

        response_data = {
            "username": user.username,
            "email": user.email,
            "roles": list(user.groups.values_list("name", flat=True)),
            "access": access_token,
            "refresh": refresh_token,
        }

        return Response(response_data, status=201)
