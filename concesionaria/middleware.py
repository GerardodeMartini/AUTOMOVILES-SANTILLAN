from django.conf import settings
from django.shortcuts import render


class ProximamenteMiddleware:
    """Muestra la página de 'Próximamente' cuando PROXIMAMENTE_MODE=True."""

    EXEMPT_PREFIXES = ('/static/', '/media/', '/admin/', '/panel/')

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if getattr(settings, 'PROXIMAMENTE_MODE', False):
            path = request.path_info or '/'
            if not path.startswith(self.EXEMPT_PREFIXES):
                return render(request, 'proximamente.html', status=200)
        return self.get_response(request)
