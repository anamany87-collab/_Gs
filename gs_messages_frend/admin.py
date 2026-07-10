from django.contrib import admin
from gs_messages_frend.models import Conversation, Message

# Register your models here.
admin.site.register(Message)
admin.site.register(Conversation)
