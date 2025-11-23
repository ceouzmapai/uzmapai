from django.urls import path

from .views import HomeView, InfoLawsView

app_name = "core"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("info-laws/", InfoLawsView.as_view(), name="info-laws"),
]

