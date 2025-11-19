from django.urls import path

from .views import (
    CategoryOverviewView,
    CategoryPlacesView,
    PlaceDetailView,
    districts_by_region,
)

app_name = "places"

urlpatterns = [
    path("categories/", CategoryOverviewView.as_view(), name="categories"),
    path("categories/<slug:slug>/", CategoryPlacesView.as_view(), name="category"),
    path("detail/<int:pk>/", PlaceDetailView.as_view(), name="detail"),
    path("districts/", districts_by_region, name="districts"),
]

