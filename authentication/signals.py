from django.db.models.signals import post_migrate
from django.contrib.auth.models import Group
from django.dispatch import receiver
from .enums import Role


@receiver(post_migrate)
def create_roles(sender, **kwargs):
    if sender.name == "authentication":
        for role in Role:
            Group.objects.get_or_create(name=role.value)
