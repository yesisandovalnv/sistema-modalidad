# Despliegue y operación

## Render

Backend: Python 3.12, `pip install -r requirements.txt` y `python manage.py collectstatic --noinput` durante build; el comando de inicio ejecuta migraciones y Gunicorn mediante el entrypoint. Configure PostgreSQL y todas las variables de `ENVIRONMENT.md`. El healthcheck es `/api/health/`. Gunicorn queda instalado mediante `requirements.txt`; el repositorio no incluye un manifiesto Render, por lo que los comandos de build y arranque deben configurarse en el proveedor.

Frontend: Node 20, `npm ci && npm run build`, directorio publicado `dist`, `VITE_API_BASE_URL=https://<backend>` y rewrite SPA de `/*` a `/index.html`.

## Inicio de backend con bootstrap

El contenedor Docker usa `docker/backend/entrypoint.sh`: espera PostgreSQL, aplica migraciones y ejecuta `bootstrap_superuser`. Con `DJANGO_ENV=production`, el entrypoint ejecuta Gunicorn ligado a `0.0.0.0:$PORT`; fuera de producción conserva `runserver`.

En un servicio Render que ejecuta el repositorio directamente, configure el Start Command del backend como `sh docker/backend/entrypoint.sh`. El servicio debe recibir las variables `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` y `DB_PORT` de la base PostgreSQL de producción, porque Django no consume `DATABASE_URL` directamente. Configure `DJANGO_ENV=production`, `DJANGO_SUPERUSER_USERNAME=admin` y `DJANGO_SUPERUSER_PASSWORD` como secreto privado. El comando de bootstrap solo crea la cuenta cuando no existe; no cambia una cuenta existente. Retire la variable de contraseña después de confirmar el primer arranque y cambie la contraseña desde Django Admin (`/admin/password_change/`).

Docker Compose incluido está orientado a desarrollo: monta el repositorio, usa `runserver` y Vite dev server. Su bootstrap local crea `admin` con `admin@password.com` si la cuenta aún no existe. La ruta local solo se activa con `DJANGO_ENV=development`; en producción se conservan exclusivamente las variables privadas `DJANGO_SUPERUSER_*` descritas arriba, y no se deben configurar en Coolify las variables `DJANGO_LOCAL_SUPERUSER_*`. No debe tratarse Compose como imagen productiva sin servidor WSGI, servidor estático y almacenamiento persistente de media.

## Backup y restauración

Base y media forman una unidad consistente:

```sh
pg_dump --format=custom --file=backup.dump "$DATABASE_URL"
pg_restore --clean --if-exists --dbname="$RESTORE_DATABASE_URL" backup.dump
```

Respalde `MEDIA_ROOT` en el mismo punto temporal, almacene checksums y pruebe periódicamente la restauración en un ambiente aislado. Nunca restaure sobre producción o desarrollo sin una ventana aprobada. Verifique conteos, migraciones, archivos descargables y healthcheck después de restaurar.
