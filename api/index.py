"""
Vercel serverless entry point (Python / WSGI).

Vercel builds this file with @vercel/python and routes every request to it.
See vercel.json. The online database is configured with DATABASE_URL.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "goodwill.settings")

from django.core.wsgi import get_wsgi_application  # noqa: E402

app = get_wsgi_application()
