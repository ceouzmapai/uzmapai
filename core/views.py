from django.views.generic import TemplateView
from django.utils.translation import gettext_lazy as _
from django.db.models import Count

from places.models import Category, Place
from places.forms import PlaceFilterForm


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_featured_categories(self):
        """Get all categories, ordered by name."""
        return Category.objects.order_by("name_uz")

    def get_queryset(self):
        qs = (
            Place.objects.select_related("category", "region", "district")
            .order_by("-created_at")
            .all()
        )
        region = self.request.GET.get("region")
        district = self.request.GET.get("district")
        if region:
            qs = qs.filter(region_id=region)
        if district:
            qs = qs.filter(district_id=district)
        return qs

    def get_featured_categories_with_counts(self):
        categories = self.get_featured_categories()
        category_ids = [c.id for c in categories]
        counts = {
            item["id"]: item["count"]
            for item in Category.objects.filter(id__in=category_ids)
            .annotate(count=Count("places"))
            .values("id", "count")
        }
        for cat in categories:
            cat.places_count = counts.get(cat.id, 0)
        return categories

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        places = self.get_queryset()
        context.update(
            {
                "featured_categories": self.get_featured_categories_with_counts(),
                "recommended_places": places[:6],
                "results_count": places.count(),
                "selected_region": self.request.GET.get("region") or "",
                "selected_district": self.request.GET.get("district") or "",
                "filter_form": PlaceFilterForm(data=self.request.GET or None),
                "page_title": _("Uzbekistan travel guide"),
                "page_description": _(
                    "Find restaurants, history, routes and essential services across Uzbekistan."
                ),
            }
        )
        return context


class InfoLawsView(TemplateView):
    template_name = "core/info_laws.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": _("Information & Laws"),
                "page_description": _("Important information and legal guidance for travelers in Uzbekistan"),
            }
        )
        return context
