from django.urls import path
from . import views
app_name = 'gs_messages_frend'

urlpatterns = [
    path('users/', views.user_list, name='user_list'),
    path('', views.chat_list, name='chat_list'),
    path('', views.messages_home, name='messages_home'),
    path('search/', views.user_search, name='user_search'),
    #path('start/<int:user_id>/', views.start_chat, name='start_chat'),
    #path('room/<int:conversation_id>/', views.chat_room, name='chat_room'),
    path('start/<int:user_id>/', views.start_chat, name='start_chat'),
    path('chat/<int:user_id>/', views.chat_room, name='chat_room'),
    path('chat/', views.chat_room, name='chat_room'),
]