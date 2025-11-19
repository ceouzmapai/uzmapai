from django.conf import settings
from django.db.models import F
from django.utils import timezone

from core.models import VisitLog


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

