from typing import Any, Iterable, Union
from rest_framework.permissions import BasePermission
from .enums import Role


class RolePermission(BasePermission):
    allowed_roles: Iterable[Role]

    def __init__(self, *roles: Union[Role, Iterable[Role]]) -> None:
        flattened_roles: list[Role] = []

        for role in roles:
            if isinstance(role, Role):
                flattened_roles.append(role)
            elif isinstance(role, (list, tuple)):
                for r in role:
                    if not isinstance(r, Role):
                        raise TypeError(f"Expected Role, got {type(r)}")
                    flattened_roles.append(r)
            else:
                raise TypeError(f"Expected Role or iterable of Role, got {type(role)}")

        self.allowed_roles = flattened_roles

    def has_permission(self, request: Any, view: Any) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False

        user_roles = set(request.user.groups.values_list("name", flat=True))
        allowed = {role.value for role in self.allowed_roles}
        return bool(user_roles & allowed)
