from django.views.generic import TemplateView
from django.utils.translation import gettext_lazy as _


class AIRoadmapView(TemplateView):
    template_name = "dashboard/ai_roadmap.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": _("AI roadmap (coming soon)"),
                "page_description": _("Upcoming AI concierge features for Tourist Uz."),
            }
        )
        return context


class AIChatView(TemplateView):
    template_name = "dashboard/ai_chat.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update({
            "page_title": _("AI Chat"),
            "page_description": _("Ask the assistant. DB results are shown as cards."),
        })
        return context
