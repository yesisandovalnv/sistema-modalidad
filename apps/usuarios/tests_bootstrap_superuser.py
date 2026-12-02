import os
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase

from apps.usuarios.models import CustomUser


class BootstrapSuperuserCommandTests(TestCase):
    def run_bootstrap(self, **env):
        values = {
            "DJANGO_ENV": "production",
            "DJANGO_SUPERUSER_USERNAME": "bootstrap-admin-test",
            "DJANGO_SUPERUSER_PASSWORD": "Temporary-Password-For-Test-Only-2026",
            **env,
        }
        with patch.dict(os.environ, values, clear=False):
            call_command("bootstrap_superuser", verbosity=0)

    def test_creates_superuser_only_in_production(self):
        with patch.dict(os.environ, {
            "DJANGO_ENV": "development",
            "DJANGO_SUPERUSER_USERNAME": "bootstrap-admin-test",
            "DJANGO_SUPERUSER_PASSWORD": "Temporary-Password-For-Test-Only-2026",
        }, clear=False):
            call_command("bootstrap_superuser", verbosity=0)

        self.assertFalse(CustomUser.all_objects.filter(username="bootstrap-admin-test").exists())

    def test_creates_superuser_and_is_idempotent(self):
        self.run_bootstrap()
        user = CustomUser.all_objects.get(username="bootstrap-admin-test")
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.check_password("Temporary-Password-For-Test-Only-2026"))

        self.run_bootstrap(DJANGO_SUPERUSER_PASSWORD="Changed-Value-Must-Not-Apply-2026")
        user.refresh_from_db()
        self.assertTrue(user.check_password("Temporary-Password-For-Test-Only-2026"))
        self.assertEqual(CustomUser.all_objects.filter(username="bootstrap-admin-test").count(), 1)

    def test_creates_local_compose_superuser_when_explicitly_enabled(self):
        with patch.dict(os.environ, {
            "DJANGO_ENV": "development",
            "DJANGO_LOCAL_SUPERUSER_BOOTSTRAP": "true",
            "DJANGO_LOCAL_SUPERUSER_USERNAME": "admin",
            "DJANGO_LOCAL_SUPERUSER_PASSWORD": "admin@password.com",
        }, clear=False):
            call_command("bootstrap_superuser", verbosity=0)

        admin = CustomUser.all_objects.get(username="admin")
        self.assertTrue(admin.is_superuser)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.check_password("admin@password.com"))
        self.assertEqual(CustomUser.all_objects.filter(username="admin").count(), 1)

    def test_existing_local_admin_is_left_unchanged(self):
        user = CustomUser.all_objects.create_user(
            username="admin",
            password="Existing-Local-Password-2026",
            email="existing-admin@example.test",
            first_name="Existing",
            last_name="Administrator",
            is_active=False,
            activo=False,
        )
        original = {
            "password": user.password,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_active": user.is_active,
            "activo": user.activo,
            "is_staff": user.is_staff,
            "is_superuser": user.is_superuser,
        }

        with patch.dict(os.environ, {
            "DJANGO_ENV": "development",
            "DJANGO_LOCAL_SUPERUSER_BOOTSTRAP": "true",
            "DJANGO_LOCAL_SUPERUSER_USERNAME": "admin",
            "DJANGO_LOCAL_SUPERUSER_PASSWORD": "admin@password.com",
        }, clear=False):
            call_command("bootstrap_superuser", verbosity=0)

        user.refresh_from_db()
        self.assertEqual(
            {field: getattr(user, field) for field in original},
            original,
        )
        self.assertEqual(CustomUser.all_objects.filter(username="admin").count(), 1)

    def test_local_credentials_are_ignored_in_production(self):
        with patch.dict(os.environ, {
            "DJANGO_ENV": "production",
            "DJANGO_LOCAL_SUPERUSER_BOOTSTRAP": "true",
            "DJANGO_LOCAL_SUPERUSER_USERNAME": "admin",
            "DJANGO_LOCAL_SUPERUSER_PASSWORD": "admin@password.com",
        }, clear=False):
            call_command("bootstrap_superuser", verbosity=0)

        self.assertFalse(CustomUser.all_objects.filter(username="admin").exists())

    def test_existing_inactive_account_is_not_reactivated_or_changed(self):
        user = CustomUser.all_objects.create_user(
            username="bootstrap-admin-test",
            password="Existing-Password-Test-Only-2026",
            is_active=False,
            activo=False,
        )

        self.run_bootstrap()

        user.refresh_from_db()
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.is_active)
        self.assertFalse(user.activo)
        self.assertTrue(user.check_password("Existing-Password-Test-Only-2026"))
