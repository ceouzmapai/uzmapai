from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from django.views.generic import FormView

from .forms import RouteSearchForm
from .models import RouteQuery
from .data import ROUTE_DATA


class RouteSearchView(FormView):
    template_name = "routes/routes.html"
    form_class = RouteSearchForm
    success_url = reverse_lazy("routes:index")

    def form_valid(self, form):
        from_city = form.cleaned_data["from_city"]
        to_city = form.cleaned_data["to_city"]
        key = (from_city, to_city)
        info = ROUTE_DATA.get(
            key,
            {
                "bus": {
                    "station": f"{from_city} Bus Station",
                    "phone": "+998901234567",
                    "address": _("Central bus station"),
                },
                "train": {
                    "station": f"{from_city} Railway Station",
                    "schedule": _("Trains depart twice daily."),
                },
                "taxis": [
                    {"name": _("Local taxi dispatch"), "phone": "+998935551010"},
                ],
                "timetable": [
                    {"transport": "Bus", "time": "08:00", "notes": _("Every 2 hours")},
                    {"transport": "Train", "time": "19:00", "notes": _("Standard service")},
                ],
            },
        )

        RouteQuery.record_search(from_city, to_city)
        context = self.get_context_data(form=form)
        context.update(
            {
                "results": info,
                "submitted": True,
                "from_city": from_city,
                "to_city": to_city,
                "page_title": _("Qayerdan – Qayerga routes"),
                "page_description": _("Intercity routes, stations and taxi contacts."),
            }
        )
        return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.setdefault("submitted", False)
        context.setdefault(
            "page_title",
            _("Qayerdan – Qayerga routes"),
        )
        context.setdefault(
            "page_description",
            _("Transport tips between Uzbek cities."),
        )
        context["popular_queries"] = RouteQuery.objects.order_by("-search_count")[:5]
        return context
