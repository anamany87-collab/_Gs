from django.urls import path
from . import views
app_name="usersignup"


urlpatterns = [
     #path('', views.login, name="gs_login"),
     path('usersignup/', views.usersignup, name="gs_signup"),
     path('', views.login_view, name="gs_login"),
     path("logout/", views.logout_view, name="logout"),
     
     #Profile
     #path('gs_profile/', views.gs_update_profile, name="gs_user_profile")
]


