from django.db import models
from django.utils.translation import gettext_lazy as _


class RouteQuery(models.Model):
    from_city = models.CharField(_("From city"), max_length=120)
    to_city = models.CharField(_("To city"), max_length=120)
    search_count = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Route query")
        verbose_name_plural = _("Route queries")
        ordering = ["-updated_at"]
        unique_together = ("from_city", "to_city")

    def __str__(self):
        return f"{self.from_city} → {self.to_city}"

    @classmethod
    def record_search(cls, from_city: str, to_city: str):
        obj, _ = cls.objects.get_or_create(
            from_city=from_city,
            to_city=to_city,
            defaults={"search_count": 1},
        )
        if not _:
            obj.search_count = models.F("search_count") + 1
            obj.save(update_fields=["search_count"])
            obj.refresh_from_db(fields=["search_count"])
        return obj
