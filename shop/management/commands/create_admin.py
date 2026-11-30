"""Create / reset the Good Will Hardware admin.

    python manage.py create_admin

Defaults: hillarytaremwa7@gmail.com / Admin123
Override: python manage.py create_admin --email a@b.com --password 12345
"""

from django.core.management.base import BaseCommand

from shop.models import ADMIN_EMAIL, User


class Command(BaseCommand):
    help = "Create or reset the admin user (default hillarytaremwa7@gmail.com / Admin123)."

    def add_arguments(self, parser):
        parser.add_argument("--email", default=ADMIN_EMAIL)
        parser.add_argument("--password", default="Admin123")
        parser.add_argument("--name", default="Hillary Taremwa")

    def handle(self, *args, **options):
        email = options["email"].strip().lower()
        password = options["password"]
        name = options["name"]
        user, created = User.objects.get_or_create(
            email=email,
            defaults={"full_name": name, "is_staff": True, "is_superuser": True, "is_customer": False, "is_active": True},
        )
        user.full_name = name
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.is_customer = False
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(
            f"Admin {'created' if created else 'updated'}: {email} / {password}"
        ))
