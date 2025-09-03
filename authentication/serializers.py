from typing import Any, Dict
from rest_framework import serializers
from django.contrib.auth.models import User, Group
from .enums import Role


class RegisterSerializer(serializers.ModelSerializer[User]):
    password = serializers.CharField(write_only=True, style={"input_type": "password"})
    confirm_password = serializers.CharField(
        write_only=True, style={"input_type": "password"}
    )

    class Meta:
        model = User
        fields = ["username", "email", "password", "confirm_password"]

    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError("Password do not match")
        return data

    def create(self, validated_data: Dict[str, Any]) -> User:
        password = validated_data.pop("password")
        validated_data.pop("confirm_password")

        user: User = User(**validated_data)
        user.set_password(password)
        user.save()

        default_group: Group = Group.objects.get(name=Role.VIEWER.value)

        user.groups.add(default_group)

        return user


class RegisterResponseSerializer(serializers.Serializer):
    username = serializers.CharField()
    email = serializers.EmailField()
    roles = serializers.ListField(
        child=serializers.ChoiceField(choices=[role.value for role in Role])
    )
    access = serializers.CharField()
    refresh = serializers.CharField()
