from django.db import models
from django.conf import settings
from django.utils import timezone



class Gs_Post(models.Model):
    title = models.CharField(max_length=255)
    summary = models.TextField(blank=True)
    content = models.TextField()

    # === External Source Fields (Google News style) ===
    source_name = models.CharField(
        max_length=100, 
        blank=True, 
        help_text="e.g. BBC, CNN, Al Jazeera, Reuters"
    )
    source_url = models.URLField(
        blank=True, 
        null=True, 
        help_text="Original article link"
    )
    source_logo = models.ImageField(
        upload_to="source_logos/", 
        blank=True, 
        null=True
    )

    image = models.ImageField(upload_to="posts/", blank=True, null=True)
    category = models.CharField(max_length=100, blank=True)

    published_at = models.DateTimeField(null=True, blank=True)  # Original publish time from source
    created_at = models.DateTimeField(auto_now_add=True)        # When we added it to our database
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def save(self, *args, **kwargs):
        # Auto-generate summary if not provided
        if not self.summary and self.content:
            words = self.content.split()
            self.summary = " ".join(words[:25])
            if len(words) > 25:
                self.summary += "..."
        super().save(*args, **kwargs)

    @property
    def total_likes(self):
        return self.likes.count()

    @property
    def total_comments(self):
        return self.comments.count()

    @property
    def total_shares(self):
        return self.shares.count()

    def __str__(self):
        return self.title


class Gs_PostLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Gs_Post, related_name="likes", on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "post")

    def __str__(self):
        return f"{self.user} liked {self.post.title}"


class Gs_PostComment(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    post = models.ForeignKey(Gs_Post, related_name="comments", on_delete=models.CASCADE)
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} - {self.post.title}"

    def can_delete(self, user):
        """Check if this user can delete the comment"""
        return self.user == user


class Gs_PostShare(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True
    )
    post = models.ForeignKey(Gs_Post, related_name="shares", on_delete=models.CASCADE)
    platform = models.CharField(max_length=50, blank=True, null=True)  # WhatsApp, Facebook, X, etc.
    shared_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.post.title} shared"