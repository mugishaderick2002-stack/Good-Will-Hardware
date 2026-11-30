"""Create / reset the Good Will Hardware admin user.

Admin email:    hillarytaremwa7@gmail.com
Admin password: Admin123

Runs automatically with `python manage.py migrate`, so any online database
(Supabase / Neon / Vercel Postgres) has the admin ready. Idempotent.
"""

from django.db import migrations

ADMIN_EMAIL = "hillarytaremwa7@gmail.com"
ADMIN_PASSWORD = "Admin123"
ADMIN_NAME = "Hillary Taremwa"


def create_admin(apps, schema_editor):
    User = apps.get_model("shop", "User")
    user, _created = User.objects.get_or_create(
        email=ADMIN_EMAIL,
        defaults={"full_name": ADMIN_NAME},
    )
    user.full_name = ADMIN_NAME
    user.is_staff = True
    user.is_superuser = True
    user.is_active = True
    user.is_customer = False
    # Historical migration models don't expose set_password(); hash directly.
    from django.contrib.auth.hashers import make_password
    user.password = make_password(ADMIN_PASSWORD)
    user.save()


def remove_admin(apps, schema_editor):
    User = apps.get_model("shop", "User")
    User.objects.filter(email=ADMIN_EMAIL).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("shop", "0002_boardpost"),
    ]

    operations = [
        migrations.RunPython(create_admin, remove_admin),
    ]
