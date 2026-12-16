import os
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Crea un superusuario inicial solo si ADMIN_USER y ADMIN_PASSWORD están definidos en el entorno.'

    def handle(self, *args, **options):
        username = os.getenv('ADMIN_USER', '').strip()
        email = os.getenv('ADMIN_EMAIL', 'admin@santillan.com').strip()
        password = os.getenv('ADMIN_PASSWORD', '').strip()

        if not username or not password:
            self.stdout.write("ADMIN_USER / ADMIN_PASSWORD no definidos; omitiendo creación automática.")
            return

        if not User.objects.filter(username=username).exists():
            User.objects.create_superuser(username=username, email=email, password=password)
            self.stdout.write(self.style.SUCCESS(f"Superusuario '{username}' creado exitosamente."))
        else:
            self.stdout.write(self.style.WARNING(f"El superusuario '{username}' ya existe."))

