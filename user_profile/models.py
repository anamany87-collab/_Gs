from django.db import models
from usersignup.models import Gs_User_Signup

# Create your models here.
class Gs_UserProfile(models.Model):
    user = models.OneToOneField(Gs_User_Signup, on_delete=models.CASCADE, related_name="gs_userprofile")
    bio = models.TextField(blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    birth_date = models.DateField(blank=True, null=True)
    profile_picture = models.ImageField(
        upload_to='profile_pics/',
        blank=True,
        null=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username}'s Profile"