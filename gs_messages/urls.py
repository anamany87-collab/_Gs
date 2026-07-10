from django.urls import path
from . import views

app_name = 'gs_messages'

urlpatterns = [
    path('', views.GroupListView.as_view(), name='list'),
    path('create/', views.GroupCreateView.as_view(), name='create'),
    path('<int:pk>/', views.GroupDetailView.as_view(), name='detail'),
    path('<int:pk>/join/', views.JoinGroupView.as_view(), name='join'),
    path('<int:pk>/leave/', views.LeaveGroupView.as_view(), name='leave'),
    path('invite/<uuid:code>/', views.JoinViaInviteView.as_view(), name='join_invite'),
    path('<int:pk>/create-invite/', views.CreateGroupInviteView.as_view(), name='create_invite'),
    path('<int:pk>/members/<int:member_pk>/manage/', views.ManageGroupMemberView.as_view(), name='manage_member'),
]