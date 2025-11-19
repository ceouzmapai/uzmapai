from django.urls import path

from .views import AIRoadmapView

app_name = "dashboard"

urlpatterns = [
    path("ai-roadmap/", AIRoadmapView.as_view(), name="ai-roadmap"),
]

