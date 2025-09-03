from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Article, ArticleVersion, ArticleImage, Tag


class ArticleImageSerializer(serializers.ModelSerializer[ArticleImage]):
    class Meta:
        model = ArticleImage
        fields = ["id", "image", "caption"]
        read_only_fields = ["id"]


class ArticleVersionSerializer(serializers.ModelSerializer[ArticleVersion]):
    images = ArticleImageSerializer(many=True, read_only=True)

    class Meta:
        model = ArticleVersion
        fields = ["id", "version_number", "content", "summary", "created_at", "images"]
        read_only_fields = ["id", "version_number", "created_at", "images"]


class TagSerializer(serializers.ModelSerializer[Tag]):
    class Meta:
        model = Tag
        fields = ["id", "name", "slug"]
        read_only_fields = ["id", "slug"]


class ArticleSerializer(serializers.ModelSerializer[Article]):
    versions = ArticleVersionSerializer(many=True, read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    assigned_editors = serializers.PrimaryKeyRelatedField(
        many=True, queryset=User.objects.filter(groups__name="Editor"), required=False
    )

    class Meta:
        model = Article
        fields = [
            "id",
            "title",
            "slug",
            "author",
            "status",
            "tags",
            "created_at",
            "updated_at",
            "published_at",
            "versions",
            "assigned_editors",
        ]
        read_only_fields = [
            "id",
            "author",
            "versions",
            "created_at",
            "updated_at",
            "published_at",
        ]
