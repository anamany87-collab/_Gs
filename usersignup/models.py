from django.db import models
#imports
from django.contrib.auth.models import AbstractUser, Permission


class Gender(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"
    NON_BINARY = "Non_binary", "non_binary"


# signUP.And Accounts
class Gs_User_Signup(AbstractUser):
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    email = models.EmailField(unique=True)
    is_email_verified = models.BooleanField(default=False)
    phone_number = models.CharField(max_length=15) 
    date_of_birth = models.DateField(null=True, blank=True)
    
    #Gender    
    gender = models.CharField(
        max_length=20,
        choices=Gender.choices
    )
    
    user_permissions = models.ManyToManyField(
        Permission,
        related_name="usersignup_user_set",  # must be unique
        blank=True,
    )
    
    def __str__(self):
        return f"Username: {self.username}  Name: {self.first_name}-{self.last_name} Email: {self.email}"
