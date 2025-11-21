from django.conf import settings
from django.core.cache import cache
from django.utils.translation import get_language

from places.models import Category, Region, District


def _cached_queryset(key, queryset, timeout=3600):
    data = cache.get(key)
    if data is None:
        data = list(queryset)
        cache.set(key, data, timeout)
    return data


def sidebar_context(request):
    from django.utils.translation import get_language
    lang = get_language()
    categories = Category.objects.order_by("name_uz")
    # Convert to dict with translated names
    categories_list = []
    for cat in categories:
        categories_list.append({
            "id": cat.id,
            "name": cat.get_name(lang),
            "slug": cat.slug,
            "icon": cat.icon,
        })
    categories = _cached_queryset(
        f"sidebar_categories_{lang}",
        categories_list,
    )
    regions = _cached_queryset(
        "sidebar_regions",
        Region.objects.order_by("name").values("id", "name"),
    )

    selected_region = request.GET.get("region")
    district_key = f"sidebar_districts_{selected_region or 'all'}"
    if selected_region:
        districts = _cached_queryset(
            district_key,
            District.objects.filter(region_id=selected_region)
            .order_by("name")
            .values("id", "name"),
            timeout=900,
        )
    else:
        districts = _cached_queryset(
            district_key,
            District.objects.order_by("name").values("id", "name"),
            timeout=900,
        )

    return {
        "sidebar_categories": categories,
        "sidebar_regions": regions,
        "sidebar_districts": districts,
        "available_languages": settings.LANGUAGES,
        "current_language": get_language(),
        "selected_region": request.GET.get("region", ""),
        "selected_district": request.GET.get("district", ""),
    }


def seo_defaults(request):
    return {
        "meta_title": "UzmapAI",
        "meta_description": "UzmapAI — Uzbekistan travel guide with places, routes, and essential services.",
        "meta_image": request.build_absolute_uri("/static/images/cover.webp")
        if request
        else "/static/images/cover.webp",
    }

