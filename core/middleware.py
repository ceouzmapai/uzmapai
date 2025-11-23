from django.conf import settings
from django.db.models import F
from django.utils import timezone

from core.models import VisitLog


class NgrokCsrfMiddleware:
    """
    Middleware to dynamically add ngrok URLs to CSRF_TRUSTED_ORIGINS.
    This allows the app to work with ngrok without hardcoding the temporary URL.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Get the host from the request
        host = request.get_host()
        
        # Check if it's a ngrok URL and add it to trusted origins if not already there
        if 'ngrok' in host.lower():
            ngrok_origin = f'https://{host}'
            if ngrok_origin not in settings.CSRF_TRUSTED_ORIGINS:
                settings.CSRF_TRUSTED_ORIGINS.append(ngrok_origin)
        
        response = self.get_response(request)
        return response


class DebugHeaderLoggingMiddleware:
    """
    Temporary middleware (DEBUG only) to log headers and cookies for troubleshooting
    language change issues over ngrok. Logs Origin, Host, incoming cookies and any
    Set-Cookie headers on the response for requests to `/i18n/setlang/` and the next GET.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            from django.conf import settings
        except Exception:
            settings = None

        path = request.path
        should_log = False
        if settings and getattr(settings, 'DEBUG', False):
            if path.startswith('/i18n/setlang') or path in ('/', '/uz/', '/ru/', '/en/') or path.startswith('/i18n/'):
                should_log = True

        if should_log:
            try:
                origin = request.META.get('HTTP_ORIGIN')
                host = request.get_host()
                cookies = dict(request.COOKIES)
                print('\n[DebugHeaderLoggingMiddleware] REQUEST PATH:', path)
                print('  Host:', host)
                print('  Origin:', origin)
                print('  Cookies:', cookies)
            except Exception as e:
                print('DebugHeaderLoggingMiddleware read error:', e)

        response = self.get_response(request)

        if should_log:
            try:
                # Collect all Set-Cookie headers
                set_cookies = [v for k, v in response.items() if k.lower() == 'set-cookie']
                print('[DebugHeaderLoggingMiddleware] RESPONSE Set-Cookie headers:')
                if set_cookies:
                    for sc in set_cookies:
                        print('   ', sc)
                else:
                    print('   <none>')
                print('[DebugHeaderLoggingMiddleware] END')
            except Exception as e:
                print('DebugHeaderLoggingMiddleware write error:', e)

        return response


class VisitLogMiddleware:
    """
    Simple middleware that counts page views per day for analytics.
    Skips admin, static and API endpoints to keep stats focused on public pages.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        path = request.path
        skip_paths = (
            path.startswith("/admin/"),
            path.startswith("/api/"),
            settings.STATIC_URL and path.startswith(settings.STATIC_URL),
            settings.MEDIA_URL and path.startswith(settings.MEDIA_URL),
        )
        if not any(skip_paths):
            self._increment_visit()
        return response

    def _increment_visit(self):
        today = timezone.localdate()
        visit, created = VisitLog.objects.get_or_create(date=today, defaults={"visits": 1})
        if not created:
            VisitLog.objects.filter(pk=visit.pk).update(visits=F("visits") + 1)


