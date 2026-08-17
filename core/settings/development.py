from core.settings.base import *
import os

DEBUG = True

SECRET_KEY = os.getenv("SECRET_KEY", "django-insecure-dev-key-for-localwork")

ALLOWED_HOSTS = ["*"]

CORS_ALLOW_ALL_ORIGINS = True

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Для разработки используем локальное кэширование в памяти вместо Redis
# В продакшене используется Redis из base.py
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "unique-snowflake",
    }
}

