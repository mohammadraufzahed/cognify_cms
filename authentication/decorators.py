from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.models import User
from typing import Union, Iterable, Callable
from .enums import Role


def group_required(roles: Union[Role, Iterable[Role]]) -> Callable:
    if isinstance(roles, Role):
        roles = [roles]

    role_names = [role.value for role in roles]

    def in_group(u: User) -> bool:
        return u.is_authenticated and u.groups.filter(name__in=role_names).exists()

    return user_passes_test(in_group)


is_admin = group_required(Role.ADMIN)
is_editor = group_required(Role.EDITOR)
is_viewer = group_required(Role.VIEWER)
