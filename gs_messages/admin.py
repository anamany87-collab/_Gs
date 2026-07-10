from django.contrib import admin
from gs_messages.models import Gs_GroupInvite, Gs_GroupMessage, Gs_GroupMember, Gs_Group

# Register your models here.
admin.site.register(Gs_GroupInvite)
admin.site.register(Gs_GroupMessage)
admin.site.register(Gs_GroupMember)
admin.site.register(Gs_Group)
#admin.site.register(Gs_GroupManager)
