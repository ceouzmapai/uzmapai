from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.utils.http import urlencode
from django.views.decorators.http import require_GET
from django.views.generic import DetailView, TemplateView
from django.db.models import F

from .forms import PlaceFilterForm
from .models import Category, Place, District


class CategoryOverviewView(TemplateView):
    """Legacy view repurposed to show services (places) instead of categories.

    This view now provides a `places` context variable that templates should
    iterate over. It keeps the same template `places/categories.html` but the
    markup has been updated to treat entries as `Place` instances.
    """
    template_name = "places/categories.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        places = (
            Place.objects.select_related("category", "region", "district")
            .order_by("-created_at")
        )
        # Apply optional region/district filters from query params to match home behaviour
        region = self.request.GET.get("region")
        district = self.request.GET.get("district")
        if region:
            places = places.filter(region_id=region)
        if district:
            places = places.filter(district_id=district)

        context.update(
            {
                "places": places,
                "page_title": _("Services"),
                "page_description": _("Discover services across Uzbekistan."),
            }
        )
        return context


class CategoryPlacesView(TemplateView):
    template_name = "places/category_detail.html"
    paginate_by = 9

    def get_category(self):
        return get_object_or_404(Category, slug=self.kwargs["slug"])

    def get_queryset(self):
        category = self.get_category()
        qs = (
            Place.objects.filter(category=category)
            .select_related("region", "district", "category")
            .order_by("-created_at")
        )
        region = self.request.GET.get("region")
        district = self.request.GET.get("district")
        if region:
            qs = qs.filter(region_id=region)
        if district:
            qs = qs.filter(district_id=district)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category = self.get_category()
        queryset = self.get_queryset()
        paginator = Paginator(queryset, self.paginate_by)
        page_number = self.request.GET.get("page")
        page_obj = paginator.get_page(page_number)
        filter_form = PlaceFilterForm(
            data=self.request.GET or None,
            region_id=self.request.GET.get("region"),
        )
        context.update(
            {
                "category": category,
                "page_obj": page_obj,
                "filter_form": filter_form,
                "page_title": f"{category.get_name()} | Tourist Uz",
                "page_description": category.get_description() or category.get_name(),
            }
        )
        return context


class PlaceDetailView(DetailView):
    model = Place
    template_name = "places/place_detail.html"
    context_object_name = "place"

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        Place.objects.filter(pk=obj.pk).update(views_count=F("views_count") + 1)
        obj.refresh_from_db(fields=["views_count"])
        return obj

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        place = self.object
        
        from django.utils.translation import get_language
        lang = get_language()
        
        # Generate map links if not provided
        google_maps_link = place.google_maps_link
        yandex_maps_link = place.yandex_maps_link
        
        address = place.get_address(lang)
        if not google_maps_link and address:
            google_maps_link = f"https://maps.google.com/?{urlencode({'q': address})}"
        
        if not yandex_maps_link and address:
            yandex_maps_link = f"https://yandex.uz/maps/?{urlencode({'text': address})}"
        
        place_name = place.get_name(lang)
        place_desc = place.get_description(lang)
        
        context.update(
            {
                "google_maps_link": google_maps_link,
                "yandex_maps_link": yandex_maps_link,
                "page_title": f"{place_name} | Tourist Uz",
                "page_description": place_desc[:150] if place_desc else "",
            }
        )
        return context


@require_GET
def districts_by_region(request):
    region_id = request.GET.get("region_id")
    qs = District.objects.filter(region_id=region_id).order_by("name") if region_id else District.objects.none()
    data = [{"id": item.id, "name": item.name} for item in qs]
    return JsonResponse({"results": data})
