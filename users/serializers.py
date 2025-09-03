from django.contrib.auth.models import User, Group
from authentication.enums import Role
from rest_framework import serializers
from typing import List


class UserIdsSerializer(serializers.Serializer):
    ids = serializers.ListField(
        child=serializers.IntegerField(), help_text="List of user ids"
    )


class UserDetailSerializer(serializers.ModelSerializer[User]):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "roles", "is_active", "is_staff"]

    def get_roles(self, instance: User) -> List[str]:
        return list(instance.groups.values_list("name", flat=True))


class UserUpdateSerializer(serializers.ModelSerializer[User]):
    roles = serializers.ListField(
        child=serializers.ChoiceField(choices=Role.choices()), required=False
    )

    class Meta:
        model = User
        fields = ["username", "email", "is_active", "is_staff", "roles"]

    def update(self, instance: User, validated_data: dict) -> User:
        roles = validated_data.pop("roles", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if roles is not None:
            instance.groups.clear()
            for role_name in roles:
                group = Group.objects.get(name=role_name)
                instance.groups.add(group)
        return instance


class UserCreateSerializer(serializers.ModelSerializer[User]):
    password = serializers.CharField(write_only=True, required=True)
    confirm_password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "confirm_password",
            "is_active",
            "is_staff",
        ]

    def validate(self, data: dict) -> dict:
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError({"password": "Passwords do not match"})
        return data

    def create(self, validated_data: dict) -> User:
        validated_data.pop("confirm_password")
        user = User(**validated_data)
        user.set_password(validated_data["password"])
        user.save()
        return user
