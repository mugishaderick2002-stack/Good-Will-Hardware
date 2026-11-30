"""
Django settings for the Good Will Hardware e-commerce website.

Hardware store in Rwebikona, along Mbarara-Bushenyi Road, Mbarara City, Uganda.
Phones: 0764176632 / 0743646057.

Uses an ONLINE database (PostgreSQL) in production. Set the DATABASE_URL
environment variable, e.g. on Vercel, to your Supabase / Neon / Railway
PostgreSQL connection string:

    DATABASE_URL=postgresql://user:password@host:5432/dbname?sslmode=require

A local SQLite file is used automatically ONLY when DATABASE_URL is not set
(useful for local development). The site itself runs on pure HTML + CSS +
Django + Python; there is no JavaScript anywhere.
"""

import os
from pathlib import Path
from urllib.parse import parse_qsl, unquote, urlparse

BASE_DIR = Path(__file__).resolve().parent.parent

# --------------------------------------------------------------------------
# Core / security
# --------------------------------------------------------------------------
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-dev-key-good-will-hardware-change-me-in-production",
)

def _env_bool(name, default=False):
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}

DEBUG = _env_bool("DJANGO_DEBUG", default=not os.environ.get("VERCEL"))

_default_hosts = ["localhost", "127.0.0.1", "0.0.0.0", ".vercel.app", ".now.sh"]
ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get("DJANGO_ALLOWED_HOSTS", ",".join(_default_hosts)).split(",")
    if h.strip()
]
if DEBUG and "*" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append("*")

CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").split(",")
    if o.strip()
]
if os.environ.get("VERCEL_URL"):
    CSRF_TRUSTED_ORIGINS.append("https://" + os.environ["VERCEL_URL"])
if os.environ.get("VERCEL_PROJECT_PRODUCTION_URL"):
    CSRF_TRUSTED_ORIGINS.append("https://" + os.environ["VERCEL_PROJECT_PRODUCTION_URL"])

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# --------------------------------------------------------------------------
# Applications
# --------------------------------------------------------------------------
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "shop",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "goodwill.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "shop.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "goodwill.wsgi.application"
ASGI_APPLICATION = "goodwill.asgi.application"

# --------------------------------------------------------------------------
# Online database (PostgreSQL) with local SQLite fallback
# --------------------------------------------------------------------------
def _database_from_url(url):
    """Parse a postgres:// DATABASE_URL into Django DATABASES settings."""
    parsed = urlparse(url)
    engine = "django.db.backends.postgresql"
    scheme = parsed.scheme.lower()
    if scheme in {"sqlite", "sqlite3"}:
        return {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": unquote(parsed.path.lstrip("/")) or ":memory:",
        }
    # Support postgres:// and postgresql:// (Supabase, Neon, Railway, Render...)
    name = unquote(parsed.path.lstrip("/")) or "postgres"
    options = dict(parse_qsl(parsed.query))
    sslmode = options.pop("sslmode", None)
    host = parsed.hostname or "localhost"
    # Managed cloud Postgres providers require TLS.
    if sslmode is None and host not in {"localhost", "127.0.0.1", "::1"}:
        sslmode = "require"
    db_options = {}
    if sslmode:
        db_options["sslmode"] = sslmode
    return {
        "ENGINE": engine,
        "NAME": name,
        "USER": unquote(parsed.username or ""),
        "PASSWORD": unquote(parsed.password or ""),
        "HOST": host,
        "PORT": parsed.port or 5432,
        "CONN_MAX_AGE": int(os.environ.get("DB_CONN_MAX_AGE", "600")),
        "OPTIONS": {**options, **db_options},
    }


_database_url = os.environ.get("DATABASE_URL", "").strip()

if _database_url:
    DATABASES = {"default": _database_from_url(_database_url)}
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }

# --------------------------------------------------------------------------
# Authentication (custom user: email + full name + phone)
# --------------------------------------------------------------------------
AUTH_USER_MODEL = "shop.User"
LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/"

# Password rules are enforced by our own forms (customers: 5-8 digit numeric
# passwords). Disable Django's built-in validators so nothing extra rejects
# short numeric passwords.
AUTH_PASSWORD_VALIDATORS = []

# --------------------------------------------------------------------------
# Internationalization
# --------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Kampala"
USE_I18N = True
USE_TZ = True

# --------------------------------------------------------------------------
# Static & media files
# --------------------------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"] if (BASE_DIR / "static").exists() else []

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --------------------------------------------------------------------------
# Misc
# --------------------------------------------------------------------------
DATA_UPLOAD_MAX_MEMORY_SIZE = 20 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 20 * 1024 * 1024
