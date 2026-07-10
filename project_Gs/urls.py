"""
URL configuration for project_Gs project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf.urls.static import static
from django.conf import settings
from usersignup import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.login_view),
    path('accounts/', include('allauth.urls')),
    path('usersignup/', include("usersignup.urls")),
    # project urls.py
    path('user_profile/', include(('user_profile.urls', 'user_profile'),
                              namespace='user_profile')),
    path('posts/', include("posts.urls")),
    path('gs_messages/', include('gs_messages.urls')),
    path('gs_messages_frend/', include('gs_messages_frend.urls')),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    

