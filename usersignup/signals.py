from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import Gs_User_Signup


@receiver(post_save,sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Gs_User_Signup.objects.create(user=instance)
        

@receiver(post_save,sender=User)
def save_profile(sender, instance, created, **kwargs):
    instance.objects.save()
        
