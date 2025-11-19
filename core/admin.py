from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import VisitLog


@admin.register(VisitLog)
class VisitLogAdmin(ModelAdmin):
    list_display = ("date", "visits")
    ordering = ("-date",)
