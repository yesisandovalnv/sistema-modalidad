# Variables de entorno

Parta de `.env.example`; `.env` nunca debe versionarse.

| Variable | Uso |
|---|---|
| `DJANGO_ENV` | `development` o `production` |
| `SECRET_KEY` | Obligatoria y secreta en producción |
| `DEBUG` | Debe ser `False` en producción |
| `ALLOWED_HOSTS` | Hosts explícitos separados por comas |
| `CORS_ALLOWED_ORIGINS` | Orígenes frontend completos y explícitos |
| `CSRF_TRUSTED_ORIGINS` | Orígenes HTTPS confiables |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | PostgreSQL |
| `REPORT_EXPORT_MAX_ROWS` | Límite de exportación CSV |
| `VITE_API_BASE_URL` | Origen público del backend, sin `/api` y sin barra final |
| `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_PASSWORD` | Bootstrap opcional del primer superusuario; solo se procesa si `DJANGO_ENV=production`. Configurar como variables privadas del backend y retirar tras el primer arranque. |
| `DJANGO_SUPERUSER_EMAIL` | Correo opcional del superusuario inicial de producción. |
| `DJANGO_LOCAL_SUPERUSER_BOOTSTRAP`, `DJANGO_LOCAL_SUPERUSER_USERNAME`, `DJANGO_LOCAL_SUPERUSER_PASSWORD` | Credenciales locales de Compose; solo se procesan con `DJANGO_ENV=development` y el bootstrap explícitamente habilitado. Compose usa `admin` y `admin@password.com` como valores predeterminados. No se usan en producción. |

Producción rechaza el arranque sin `SECRET_KEY` y `ALLOWED_HOSTS`. No use comodines. `USE_TZ=True` y la zona configurada es `America/Lima`; el navegador presenta fechas en su zona local.
