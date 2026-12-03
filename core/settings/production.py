from .base import *
from django.core.exceptions import ImproperlyConfigured

DEBUG = False
if not os.getenv('SECRET_KEY') or SECRET_KEY == 'django-insecure-default':
    raise ImproperlyConfigured('SECRET_KEY debe configurarse explícitamente en producción.')
ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '').split(',') if os.getenv('ALLOWED_HOSTS') else []
if not ALLOWED_HOSTS:
    raise ImproperlyConfigured('ALLOWED_HOSTS debe configurarse explícitamente en producción.')

CSRF_TRUSTED_ORIGINS = [value for value in os.getenv('CSRF_TRUSTED_ORIGINS', '').split(',') if value]

# WhiteNoise sirve /static/ (admin, DRF) cuando DEBUG=False. Solo en producción
# para no exigir el paquete en entornos locales.
MIDDLEWARE = list(MIDDLEWARE)
MIDDLEWARE.insert(
    MIDDLEWARE.index('django.middleware.security.SecurityMiddleware') + 1,
    'whitenoise.middleware.WhiteNoiseMiddleware',
)
# Servir también desde los static/ de cada app: no depende de que STATIC_ROOT
# sobreviva al montaje de volúmenes del despliegue.
WHITENOISE_USE_FINDERS = True
STORAGES = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage'},
}

# HTTPS: desactivar con SECURE_SSL_REDIRECT=False mientras el dominio se sirva por http
# (p. ej. dominio sslip.io de Coolify sin certificado).
_https = os.getenv('SECURE_SSL_REDIRECT', 'True').lower() == 'true'
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = _https
SESSION_COOKIE_SECURE = _https
CSRF_COOKIE_SECURE = _https

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'INFO',
        },
        'django.request': {
            'handlers': ['console'],
            'level': 'WARNING',
        },
    },
}
