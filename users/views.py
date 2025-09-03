from rest_framework import viewsets, permissions, serializers, status
from django.contrib.auth.models import User
from authentication.permissions import AdminPermission
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.request import Request

from .serializers import (
    UserDetailSerializer,
    UserUpdateSerializer,
    UserIdsSerializer,
    UserCreateSerializer,
)


@extend_schema_view(
    list=extend_schema(tags=["Admin Users"], responses=UserDetailSerializer(many=True)),
    retrieve=extend_schema(tags=["Admin Users"], responses=UserDetailSerializer),
    create=extend_schema(
        tags=["Admin Users"],
        request=UserCreateSerializer,
        responses=UserDetailSerializer,
    ),
    update=extend_schema(
        tags=["Admin Users"],
        request=UserUpdateSerializer,
        responses=UserDetailSerializer,
    ),
    partial_update=extend_schema(
        tags=["Admin Users"],
        request=UserUpdateSerializer,
        responses=UserDetailSerializer,
    ),
    destroy=extend_schema(tags=["Admin Users"], responses=None),
    reset_password=extend_schema(
        tags=["Admin Users"],
        request=serializers.Serializer,
        responses=UserDetailSerializer,
    ),
    bulk_delete=extend_schema(
        tags=["Admin Users"],
        request=UserIdsSerializer,
        responses=None,
    ),
)
class UserAdminViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserDetailSerializer
    permission_classes = [permissions.IsAuthenticated, AdminPermission]

    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["is_active", "is_staff", "groups__name"]
    search_fields = ["username", "email", "groups__name"]
    ordering_fields = ["username", "email", "is_active", "is_staff"]
    ordering = ["username"]

    def get_serializer_class(self) -> type[serializers.Serializer]:
        if self.action in ["update", "partial_update"]:
            return UserUpdateSerializer
        elif self.action == "create":
            return UserCreateSerializer
        return UserDetailSerializer

    @action(detail=True, methods=["post"], url_path="reset-password")
    def reset_password(self, request: Request, pk: int = None) -> Response:
        user: User = self.get_object()
        new_password: str = request.data.get("password")
        if not new_password:
            return Response(
                {"detail": "Password is required"}, status=status.HTTP_400_BAD_REQUEST
            )
        user.set_password(new_password)
        user.save()
        serializer = self.get_serializer(user)
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="bulk-delete")
    def bulk_delete(self, request: Request) -> Response:
        serializer = UserIdsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ids = serializer.validated_data.get("ids", [])

        users = User.objects.filter(id__in=ids)
        deleted_count = users.count()
        users.delete()
        return Response({"deleted": deleted_count}, status=status.HTTP_200_OK)
