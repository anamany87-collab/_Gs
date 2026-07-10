from django.urls import path
from . import views
app_name="user_profile"

urlpatterns = [
    path('gs_update/<int:pk>/', views.gs_profile_update, name="gs_update"),
    path('gs_public_view/<str:username>/', views.gs_public_profile, name="gs_public_view"),
    path('gs_public/<int:pk>/', views.gs_public_profile_pk, name="gs_public"),
   # path(),
   # path(),
   # path(),
]
