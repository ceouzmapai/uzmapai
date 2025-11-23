from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin

from .models import Region, District, Category, Place


@admin.register(Region)
class RegionAdmin(ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(District)
class DistrictAdmin(ModelAdmin):
    list_display = ("name", "region")
    list_filter = ("region",)
    search_fields = ("name", "region__name")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ("name_uz", "slug", "icon", "image")
    search_fields = ("name_uz", "name_ru", "name_en")
    prepopulated_fields = {"slug": ("name_uz",)}
    fieldsets = (
        (_("Uzbek"), {
            "fields": ("name_uz", "description_uz")
        }),
        (_("Russian"), {
            "fields": ("name_ru", "description_ru")
        }),
        (_("English"), {
            "fields": ("name_en", "description_en")
        }),
        (_("General"), {
            "fields": ("slug", "icon", "image")
        }),
    )


@admin.register(Place)
class PlaceAdmin(ModelAdmin):
    list_display = ("name_uz", "category", "region", "district", "views_count", "created_at")
    list_filter = ("category", "region")
    search_fields = ("name_uz", "name_ru", "name_en", "address_uz", "address_ru", "address_en")
    readonly_fields = ("views_count", "created_at", "updated_at")
    autocomplete_fields = ("category", "region", "district")
    fieldsets = (
        (_("Uzbek"), {
            "fields": ("name_uz", "description_uz", "address_uz")
        }),
        (_("Russian"), {
            "fields": ("name_ru", "description_ru", "address_ru")
        }),
        (_("English"), {
            "fields": ("name_en", "description_en", "address_en")
        }),
        (_("General"), {
            "fields": ("category", "region", "district", "phone", "work_hours", "google_maps_link", "yandex_maps_link", "main_image")
        }),
        (_("Social Links"), {
            "fields": ("telegram_link", "instagram_link", "facebook_link"),
            "description": _("Add social media links (Instagram, Telegram, Facebook)")
        }),
        (_("Gallery"), {
            "fields": ("gallery_image_1", "gallery_image_2", "gallery_image_3"),
            "description": _("Upload up to 3 additional images for the gallery (optional)")
        }),
        (_("Statistics"), {
            "fields": ("views_count", "created_at", "updated_at")
        }),
    )
