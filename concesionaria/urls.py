"""
URL configuration for concesionaria project.
"""
from django.contrib import admin
from django.urls import path, include, re_path
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve


def serve_media_cached(request, path, document_root=None):
    """Sirve archivos de media con cabecera Cache-Control para Cloudflare."""
    response = serve(request, path, document_root=document_root)
    if not settings.DEBUG and response.status_code == 200:
        response.setdefault('Cache-Control', 'public, max-age=604800')
    return response


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('catalogo.urls', namespace='catalogo')),
    # Servir archivos multimedia (fotos de vehículos) tanto en desarrollo como en producción
    re_path(r'^media/(?P<path>.*)$', serve_media_cached, {'document_root': settings.MEDIA_ROOT}),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

