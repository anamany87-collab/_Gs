import uuid
from django.conf import settings
from django.db import models


class Gs_GroupManager(models.Manager):
    def create_group(self, *, name, creator, description="", visibility="private", icon=None):
        group = self.create(
            name=name,
            creator=creator,
            description=description,
            visibility=visibility,
            icon=icon,
        )
        return group


class Gs_Group(models.Model):
    """
    A group entity that users can join and interact in.
    """

    class Visibility(models.TextChoices):
        PUBLIC = "public", "Public"
        PRIVATE = "private", "Private"
        INVITE_ONLY = "invite_only", "Invite Only"

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    icon = models.ImageField(upload_to="group_icons/", blank=True, null=True)

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_groups"
    )

    visibility = models.CharField(
        max_length=20,
        choices=Visibility.choices,
        default=Visibility.PRIVATE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ✅ custom manager attached here
    objects = Gs_GroupManager()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)

        # Creator becomes SUPER ADMIN automatically
        if is_new:
            Gs_GroupMember.objects.create(
                group=self,
                user=self.creator,
                role=Gs_GroupMember.Role.SUPER_ADMIN
            )


class Gs_GroupMember(models.Model):
    """
    Links users to groups with roles.
    """

    class Role(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super Admin"
        SUB_ADMIN = "sub_admin", "Sub Admin"
        MEMBER = "member", "Member"

    group = models.ForeignKey(
        Gs_Group,
        on_delete=models.CASCADE,
        related_name="members"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_memberships"
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("group", "user")
        indexes = [
            models.Index(fields=["group", "user"]),
            models.Index(fields=["role"]),
        ]

    def __str__(self):
        return f"{self.user} - {self.group} ({self.role})"


class Gs_GroupInvite(models.Model):
    """
    Invite system for restricted groups.
    """

    group = models.ForeignKey(
        Gs_Group,
        on_delete=models.CASCADE,
        related_name="invites"
    )

    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_invites_created"
    )

    email = models.EmailField(blank=True, null=True)

    used_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="group_invites_used"
    )

    used_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["group"]),
        ]

    def __str__(self):
        return f"Invite {self.code} for {self.group}"


class Gs_GroupMessage(models.Model):
    """
    Group chat messages.
    """

    group = models.ForeignKey(
        Gs_Group,
        on_delete=models.CASCADE,
        related_name="messages"
    )

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="group_messages"
    )

    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [
            models.Index(fields=["group", "created_at"]),
        ]

    def __str__(self):
        return f"{self.sender} @ {self.group}"