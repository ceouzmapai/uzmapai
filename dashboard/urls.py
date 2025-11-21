from django.urls import path

from .views import AIRoadmapView, AIChatView

app_name = "dashboard"

urlpatterns = [
    path("ai-roadmap/", AIRoadmapView.as_view(), name="ai-roadmap"),
    path("ai-chat/", AIChatView.as_view(), name="ai-chat"),
]

