from django.urls import path

from .views import top_places, place_detail, chatbot, debug_api

app_name = "api"

urlpatterns = [
    path("top-places/", top_places, name="top-places"),
    path("place/<int:place_id>/", place_detail, name="place-detail"),
    path("chatbot/", chatbot, name="chatbot"),
    path("debug/", debug_api, name="debug"),
]

