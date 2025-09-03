from rest_framework import permissions
from django.http.request import HttpRequest
from authentication.enums import Role

from .models import Article


class IsAdminOrEditorAssigned(permissions.BasePermission):
    def has_permission(self, request: HttpRequest, view) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True

        return request.user.is_authenticated

    def has_object_permission(self, request: HttpRequest, view, obj: Article) -> bool:
        if request.method in permissions.SAFE_METHODS:
            return True

        if (
            request.user.is_superuser
            or request.user.groups.filter(name=Role.ADMIN).exists()
        ):
            return True

        if request.user.groups.filter(name=Role.EDITOR).exists():
            return obj.assigned_editors.filter(id=request.user.id).exists()

        return False
