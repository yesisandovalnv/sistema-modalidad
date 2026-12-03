#!/bin/sh
set -e

echo "Esperando PostgreSQL..."
until python - <<'PY'
import os
import psycopg2
conn = psycopg2.connect(
    dbname=os.environ.get('DB_NAME', 'sistema_modalidad'),
    user=os.environ.get('DB_USER', 'postgres'),
    password=os.environ.get('DB_PASSWORD', 'postgres'),
    host=os.environ.get('DB_HOST', 'db'),
    port=os.environ.get('DB_PORT', '5432'),
)
conn.close()
PY

do
  sleep 2
done

echo "Aplicando migraciones..."
python manage.py migrate

echo "Preparando superusuario inicial si corresponde..."
python manage.py bootstrap_superuser
echo "Iniciando backend..."
if [ "$#" -gt 0 ]; then
  exec "$@"
fi
if [ "$DJANGO_ENV" = "production" ]; then
  echo "Recolectando archivos estáticos..."
  python manage.py collectstatic --noinput
  exec gunicorn core.wsgi:application --bind "0.0.0.0:${PORT:-8000}"
fi
exec python manage.py runserver 0.0.0.0:8000
