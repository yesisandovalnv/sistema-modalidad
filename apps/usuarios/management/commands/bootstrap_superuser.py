import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import IntegrityError, transaction


class Command(BaseCommand):
    help = "Crea el superusuario inicial de producción si no existe."

    def handle(self, *args, **options):
        if os.environ.get("DJANGO_ENV") != "production":
            self.stdout.write("Bootstrap omitido fuera de producción.")
            return

        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")
        if not username and not password:
            self.stdout.write("Bootstrap omitido: no se configuraron credenciales.")
            return
        if not username or not password:
            self.stderr.write("Bootstrap requiere DJANGO_SUPERUSER_USERNAME y DJANGO_SUPERUSER_PASSWORD.")
            raise CommandError("Bootstrap incompleto; no se creó ninguna cuenta.")

        User = get_user_model()
        manager = User._default_manager
        all_users = User.all_objects

        if all_users.filter(username=username).exists():
            self.stdout.write("La cuenta de bootstrap ya existe; no se realizaron cambios.")
            return

        try:
            with transaction.atomic():
                if all_users.filter(username=username).exists():
                    self.stdout.write("La cuenta de bootstrap ya existe; no se realizaron cambios.")
                    return
                manager.create_superuser(
                    username=username,
                    email=os.environ.get("DJANGO_SUPERUSER_EMAIL", ""),
                    password=password,
                )
        except IntegrityError:
            # Concurrent backend starts can race on the unique username.
            # Accept only that account's creation; preserve other integrity errors.
            if not all_users.filter(username=username).exists():
                raise
            self.stdout.write("La cuenta de bootstrap ya existe; no se realizaron cambios.")
            return

        self.stdout.write("Superusuario inicial creado.")
