from enum import Enum


class Role(Enum):
    ADMIN = "Admin"
    EDITOR = "Editor"
    VIEWER = "Viewer"

    @classmethod
    def choices(cls):
        return [(role.value, role.value) for role in cls]
