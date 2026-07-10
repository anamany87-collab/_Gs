import os

from channels.auth import AuthMiddlewareStack
from channels.routing import ProtocolTypeRouter, URLRouter
from django.core.asgi import get_asgi_application

import gs_messages_frend.routing

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "project_Gs.settings")

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            gs_messages_frend.routing.websocket_urlpatterns
        )
    ),
})