from django.db import models
from django.utils.translation import gettext_lazy as _


class VisitLog(models.Model):
    date = models.DateField(_("Date"), unique=True)
    visits = models.PositiveIntegerField(_("Visits"), default=0)

    class Meta:
        ordering = ["-date"]
        verbose_name = _("Visit log")
        verbose_name_plural = _("Visit logs")

    def __str__(self):
        return f"{self.date}: {self.visits}"
