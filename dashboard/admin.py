from datetime import timedelta
import json

from django.contrib import admin
from django.template.response import TemplateResponse
from django.utils import timezone

from core.models import VisitLog
from places.models import Place, Region, District, Category
from routes.models import RouteQuery


def custom_admin_index(request, extra_context=None):
    """
    Custom admin dashboard with statistics and charts.
    """
    context = {
        **admin.site.each_context(request),
        **(extra_context or {}),
    }
    context.update(
        {
            "total_places": Place.objects.count(),
            "total_regions": Region.objects.count(),
            "total_districts": District.objects.count(),
            "total_categories": Category.objects.count(),
            "latest_places": Place.objects.select_related("region", "category").order_by("-created_at")[:5],
            "most_viewed": Place.objects.select_related("region", "category").order_by("-views_count")[:5],
            "popular_routes": RouteQuery.objects.order_by("-search_count")[:5],
        }
    )

    today = timezone.localdate()
    visit_labels = []
    visit_counts = []
    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        visit_labels.append(day.strftime("%d %b"))
        visit_counts.append(
            VisitLog.objects.filter(date=day).values_list("visits", flat=True).first() or 0
        )
    context["today_visits"] = visit_counts[-1] if visit_counts else 0
    context["visit_chart"] = json.dumps(
        {
            "labels": visit_labels,
            "data": visit_counts,
        }
    )
    return TemplateResponse(request, "admin/custom_index.html", context)


# Override admin site index
admin.site.index_template = "admin/custom_index.html"
admin.site.index = custom_admin_index
