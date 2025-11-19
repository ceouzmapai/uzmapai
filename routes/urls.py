from django.urls import path

from .views import RouteSearchView

app_name = "routes"

urlpatterns = [
    path("", RouteSearchView.as_view(), name="index"),
]

