from django.contrib import admin
from .models import Gs_Post, Gs_PostComment, Gs_PostLike, Gs_PostShare


@admin.register(Gs_Post)
class GsPostAdmin(admin.ModelAdmin):
    list_display = ('title', 'source_name', 'category', 'is_active', 'published_at', 'created_at')
    list_filter = ('is_active', 'category', 'source_name')
    search_fields = ('title', 'summary', 'content')
    readonly_fields = ('created_at', 'total_likes', 'total_comments', 'total_shares')
    ordering = ('-published_at', '-created_at')

    fieldsets = (
        ('Article Info', {
            'fields': ('title', 'summary', 'content', 'image', 'category')
        }),
        ('Source Information', {
            'fields': ('source_name', 'source_url', 'source_logo', 'published_at')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )

    def has_add_permission(self, request):
        # Only superusers can manually add posts
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_staff

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser


@admin.register(Gs_PostComment)
class GsPostCommentAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('comment', 'user__username')


@admin.register(Gs_PostLike)
class GsPostLikeAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'created_at')


@admin.register(Gs_PostShare)
class GsPostShareAdmin(admin.ModelAdmin):
    list_display = ('user', 'post', 'platform', 'shared_at')