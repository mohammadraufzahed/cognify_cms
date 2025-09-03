from rest_framework import viewsets, filters
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema, extend_schema_view
from .models import Article
from .serializers import ArticleSerializer
from .permissions import IsAdminOrEditorAssigned


@extend_schema_view(
    list=extend_schema(
        description="Retrieve a list of articles. Supports filtering by status, tags, and author.",
        tags=["Articles"],
    ),
    retrieve=extend_schema(
        description="Retrieve a single article by slug, including versions and images.",
        tags=["Articles"],
    ),
    create=extend_schema(
        description="Create a new article. Editors are auto-assigned if creator is an editor.",
        tags=["Articles"],
    ),
    update=extend_schema(
        description="Update an article. Editors can edit only assigned articles.",
        tags=["Articles"],
    ),
    partial_update=extend_schema(
        description="Partially update an article. Editors can edit only assigned articles.",
        tags=["Articles"],
    ),
    destroy=extend_schema(
        description="Delete an article. Editors can delete only assigned articles.",
        tags=["Articles"],
    ),
)
class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all().prefetch_related(
        "versions__images", "tags", "assigned_editors"
    )
    serializer_class = ArticleSerializer
    lookup_field = "slug"
    permission_classes = [IsAdminOrEditorAssigned]
    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_fields = ["status", "tags__slug", "author"]
    search_fields = ["title", "versions__content"]
    ordering_fields = ["created_at", "updated_at", "published_at"]
    ordering = ["-created_at"]

    def perform_create(self, serializer):
        article = serializer.save(author=self.request.user)
        if self.request.user.groups.filter(name="Editor").exists():
            article.assigned_editors.add(self.request.user)
