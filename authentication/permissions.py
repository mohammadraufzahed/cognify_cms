from typing import Any, Iterable, Union
from rest_framework.permissions import BasePermission
from .enums import Role


class RolePermission(BasePermission):
    """
    Base permission that allows access only to users with one or more specified roles.
    Subclasses must define `allowed_roles`.
    """

    allowed_roles: Iterable[Role]

    def has_permission(self, request: Any, view: Any) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False

        user_roles = set(request.user.groups.values_list("name", flat=True))
        allowed = {role.value for role in self.allowed_roles}
        return bool(user_roles & allowed)


class AdminPermission(RolePermission):
    allowed_roles = [Role.ADMIN]


class EditorPermission(RolePermission):
    allowed_roles = [Role.EDITOR]


class ViewerPermission(RolePermission):
    allowed_roles = [Role.VIEWER]
