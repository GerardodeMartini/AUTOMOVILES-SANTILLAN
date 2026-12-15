import json
import os
import shutil
from django.conf import settings
from django.core.management.base import BaseCommand
from catalogo.models import EntregaInstagram


class Command(BaseCommand):
    help = "Carga las 7 entregas iniciales de Instagram si la tabla está vacía."

    def handle(self, *args, **options):
        if EntregaInstagram.objects.exists():
            self.stdout.write("Ya existen entregas de Instagram cargadas; se omite seed.")
            return

        seed_dir = os.path.join(settings.BASE_DIR, 'catalogo', 'seed_entregas')
        json_path = os.path.join(seed_dir, 'entregas.json')
        if not os.path.exists(json_path):
            self.stdout.write("No se encontró entregas.json; se omite seed.")
            return

        dest_dir = os.path.join(settings.MEDIA_ROOT, 'entregas')
        os.makedirs(dest_dir, exist_ok=True)

        with open(json_path, 'r', encoding='utf-8') as f:
            items = json.load(f)

        creadas = 0
        for item in items:
            fname = item.get('imagen_filename')
            if not fname:
                continue
            src_img = os.path.join(seed_dir, fname)
            dest_img = os.path.join(dest_dir, fname)
            if os.path.exists(src_img) and not os.path.exists(dest_img):
                shutil.copyfile(src_img, dest_img)

            EntregaInstagram.objects.create(
                url_post=item['url_post'],
                shortcode=item['shortcode'],
                imagen=f"entregas/{fname}",
                caption=item.get('caption', ''),
                hashtags=item.get('hashtags', ''),
                fecha_texto=item.get('fecha_texto', 'ENTREGA RECIENTE'),
                orden=item.get('orden', 0),
                activo=item.get('activo', True),
            )
            creadas += 1

        self.stdout.write(self.style.SUCCESS(f"Se cargaron {creadas} entregas iniciales de Instagram."))
