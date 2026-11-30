"""ASGI config for the Good Will Hardware project."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "goodwill.settings")

application = get_asgi_application()
