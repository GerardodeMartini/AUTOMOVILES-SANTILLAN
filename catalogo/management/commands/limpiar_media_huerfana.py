import os

from django.conf import settings
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Detecta y elimina archivos en media/ que no están referenciados por la base de datos'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Solo lista los archivos huérfanos sin eliminarlos',
        )

    def obtener_rutas_referenciadas(self, media_root):
        from catalogo.models import EntregaInstagram, VehiculoImagen

        rutas = set()
        for imagen in VehiculoImagen.objects.values_list('imagen', flat=True):
            if imagen:
                rutas.add(os.path.normpath(os.path.join(media_root, imagen)))
        for imagen in EntregaInstagram.objects.filter(imagen__isnull=False).values_list('imagen', flat=True):
            rutas.add(os.path.normpath(os.path.join(media_root, imagen)))
        return rutas

    def handle(self, *args, **options):
        media_root = os.path.normpath(settings.MEDIA_ROOT)
        referenciadas = self.obtener_rutas_referenciadas(media_root)

        orfanos = []
        for dirpath, _dirnames, filenames in os.walk(media_root):
            for nombre in sorted(filenames):
                ruta_absoluta = os.path.normpath(os.path.join(dirpath, nombre))
                if ruta_absoluta not in referenciadas:
                    relativa = os.path.relpath(ruta_absoluta, media_root)
                    orfanos.append((ruta_absoluta, relativa))

        if not orfanos:
            self.stdout.write(self.style.SUCCESS('No se encontraron archivos huérfanos en media/.'))
            return

        total_bytes = 0
        for ruta_absoluta, relativa in orfanos:
            tamano = os.path.getsize(ruta_absoluta)
            total_bytes += tamano
            if options['dry_run']:
                self.stdout.write(f'  [huérfano] {relativa} ({tamano:,} bytes)')
            else:
                os.remove(ruta_absoluta)
                self.stdout.write(self.style.WARNING(f'Eliminado: {relativa} ({tamano:,} bytes)'))

        # Limpiar carpetas vacías que queden bajo media/ (sin tocar la raíz)
        if not options['dry_run']:
            for dirpath, _dirnames, _filenames in os.walk(media_root, topdown=False):
                if dirpath == media_root:
                    continue
                try:
                    if not os.listdir(dirpath):
                        os.rmdir(dirpath)
                except OSError:
                    pass

        if options['dry_run']:
            self.stdout.write(
                self.style.NOTICE(f'{len(orfanos)} archivo(s) huérfano(s) detectado(s). Ejecutá sin --dry-run para eliminarlos.')
            )
        else:
            self.stdout.write(self.style.SUCCESS(f'Eliminados {len(orfanos)} archivo(s), se liberaron {total_bytes / 1024:.1f} KB.'))
