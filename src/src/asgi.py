import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
from apps.chat.middlewares import JWTTokenAuthMiddleware
from apps.chat.routing import websocket_urlpatterns

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'scr.settings')

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": JWTTokenAuthMiddleware(
        AuthMiddlewareStack(
            URLRouter(
            websocket_urlpatterns
            )
        )
    ),
})