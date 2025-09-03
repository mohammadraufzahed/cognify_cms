from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from authentication.enums import Role


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    slug = models.SlugField(max_length=60, unique=True)

    def __str__(self):
        return self.name


class Article(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("review", "In Review"),
        ("published", "Published"),
        ("archived", "Archived"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    tags = models.ManyToManyField(Tag, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)
    assigned_editors = models.ManyToManyField(
        User,
        blank=True,
        related_name="assigned_articles",
        limit_choices_to={"groups__name": Role.EDITOR},
    )

    def publish(self):
        self.status = "published"
        self.published_at = timezone.now()
        self.save()

    def __str__(self):
        return self.title


class ArticleVersion(models.Model):
    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="versions"
    )
    content = models.TextField()
    summary = models.TextField(blank=True, null=True)
    version_number = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-version_number"]

    def save(self, *args, **kwargs):
        if not self.version_number:
            last = (
                ArticleVersion.objects.filter(article=self.article)
                .order_by("-version_number")
                .first()
            )
            self.version_number = 1 if not last else last.version_number + 1
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.article.title} v{self.version_number}"


class ArticleImage(models.Model):
    version = models.ForeignKey(
        ArticleVersion, on_delete=models.CASCADE, related_name="images"
    )
    image = models.ImageField(upload_to="article_images")
    caption = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.version} image"


class Snapshot(models.Model):
    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="snapshots"
    )
    data = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Snapshot {self.article} @ {self.created_at}"
