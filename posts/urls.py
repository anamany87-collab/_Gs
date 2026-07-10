from django.urls import path
from . import views

app_name = 'posts'

urlpatterns = [
    path('', views.PostListView.as_view(), name='post_list'),
    path('<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('<int:pk>/like/', views.ToggleLikeView.as_view(), name='toggle_like'),
    path('comment/<int:pk>/delete/', views.DeleteCommentView.as_view(), name='delete_comment'),
    path('comments/add/', views.post_comments, name='add_comment'),
    path('posts/<int:pk>/like/', views.toggle_like_1, name='like_post'),
]