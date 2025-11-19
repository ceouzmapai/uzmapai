from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import RouteQuery


@admin.register(RouteQuery)
class RouteQueryAdmin(ModelAdmin):
    list_display = ("from_city", "to_city", "search_count", "updated_at")
    search_fields = ("from_city", "to_city")
