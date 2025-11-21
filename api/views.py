from django.views.decorators.http import require_GET, require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.http import urlencode
from django.views.decorators.csrf import csrf_exempt
from django.utils.translation import get_language
from django.db import models
import json
import os
from dotenv import load_dotenv
load_dotenv()

from places.models import Place, Category
from routes.models import RouteQuery

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


@require_GET
def top_places(request):
    places = (
        Place.objects.order_by("-views_count")
        .values("id", "name", "address", "google_maps_link")
        [:5]
    )
    return JsonResponse({"results": list(places)})


@require_GET
def place_detail(request, place_id):
    place = get_object_or_404(
        Place.objects.select_related("category", "region", "district"),
        pk=place_id
    )
    
    lang = get_language()
    
    # Generate map links if not provided
    google_maps_link = place.google_maps_link
    yandex_maps_link = place.yandex_maps_link
    
    address = place.get_address(lang)
    if not google_maps_link and address:
        google_maps_link = f"https://maps.google.com/?{urlencode({'q': address})}"
    
    if not yandex_maps_link and address:
        yandex_maps_link = f"https://yandex.uz/maps/?{urlencode({'text': address})}"
    
    data = {
        "id": place.id,
        "name": place.get_name(lang),
        "description": place.get_description(lang),
        "address": address,
        "phone": place.phone,
        "work_hours": place.work_hours,
        "main_image": place.main_image.url if place.main_image else None,
        "gallery": place.gallery_images or [],
        "category_name": place.category.get_name(lang),
        "region_name": place.region.name,
        "district_name": place.district.name,
        "google_maps_link": google_maps_link,
        "yandex_maps_link": yandex_maps_link,
    }
    
    return JsonResponse(data)


@require_POST
@csrf_exempt
def chatbot(request):
    """Google Gemini chatbot endpoint for tourism questions"""
    try:
        data = json.loads(request.body)
        message = data.get("message", "").strip()
        conversation_history = data.get("history", [])

        if not message:
            return JsonResponse({"error": "Message is required"}, status=400)

        # Check DB first for authoritative answers
        lang = get_language()

        # Search Places by name fields
        place_qs = Place.objects.select_related('category', 'region', 'district')
        place_matches = place_qs.filter(
            models.Q(name_uz__icontains=message) |
            models.Q(name_ru__icontains=message) |
            models.Q(name_en__icontains=message)
        )

        # Search Categories
        category_matches = Category.objects.filter(
            models.Q(name_uz__icontains=message) |
            models.Q(name_ru__icontains=message) |
            models.Q(name_en__icontains=message) |
            models.Q(slug__icontains=message)
        )

        # Search recent route queries
        route_matches = RouteQuery.objects.filter(
            models.Q(from_city__icontains=message) |
            models.Q(to_city__icontains=message)
        )

        # If any place matches, return structured DB response
        if place_matches.exists():
            results = []
            for p in place_matches[:10]:
                structured = {
                    "id": p.id,
                    "name": p.get_name(lang),
                    "description": p.get_description(lang),
                    "address": p.get_address(lang),
                    "phone": p.phone,
                    "work_hours": p.work_hours,
                    "main_image": p.main_image.url if p.main_image else None,
                    "gallery": p.gallery_images or [],
                    "category": p.category.get_name(lang) if p.category else None,
                    "region": p.region.name if p.region else None,
                }
                results.append(structured)

            # Compose a short human-readable response in the same language
            if len(results) == 1:
                r = results[0]
                response_text = f"{r.get('name')} — {r.get('address') or 'No address provided'}."
                if r.get('phone'):
                    response_text += f" Phone: {r.get('phone')}"
            else:
                response_text = f"Found {len(results)} places matching your query."

            return JsonResponse({
                "source": "db",
                "structured": results,
                "response": response_text,
                "language": lang,
            })

        # If category matches, return category summary and top places
        if category_matches.exists():
            results = []
            for c in category_matches[:5]:
                places = list(c.places.select_related('region').all()[:5])
                results.append({
                    "id": c.id,
                    "name": c.get_name(lang),
                    "description": c.get_description(lang),
                    "top_places": [p.get_name(lang) for p in places],
                })

            response_text = f"Found {len(results)} categories matching your query."
            return JsonResponse({
                "source": "db",
                "structured": results,
                "response": response_text,
                "language": lang,
            })

        if route_matches.exists():
            results = [{"from": r.from_city, "to": r.to_city, "count": r.search_count} for r in route_matches[:10]]
            response_text = f"Found {len(results)} route queries matching your query."
            return JsonResponse({
                "source": "db",
                "structured": results,
                "response": response_text,
                "language": lang,
            })

        # No DB match — call external LLM (Gemini) if available
        api_key = os.getenv("GEMINI_API_KEY", "")
        if not GEMINI_AVAILABLE or not api_key:
            # LLM not configured — return a clear structured message to client
            return JsonResponse({
                "source": "llm_unavailable",
                "response": (
                    "I couldn't find a database match and the external LLM is not configured. "
                    "Please refine your query or ask about a specific place/category."
                ),
                "language": lang,
            })

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')

        lang_map = {"uz": "Uzbek", "ru": "Russian", "en": "English"}
        language_name = lang_map.get(lang, "English")

        # Build a strict system prompt and include a small DB knowledge snippet (empty here)
        system_prompt = f"""You are a helpful tourism assistant for Uzbekistan.
Answer ONLY using the information provided below. If information is not present, reply that it is not available in the database.
Respond in {language_name} language.
Be concise and factual.

Knowledge: []
"""

        # Build conversation
        messages = [system_prompt]
        for hist in conversation_history[-5:]:
            if hist.get("role") == "user":
                messages.append(f"User: {hist.get('content', '')}")
            elif hist.get("role") == "assistant":
                messages.append(f"Assistant: {hist.get('content', '')}")

        messages.append(f"User: {message}")
        prompt = "\n\n".join(messages)
        response = model.generate_content(prompt)

        return JsonResponse({
            "response": response.text,
            "language": lang,
            "source": "llm",
        })
        
    except Exception as e:
        return JsonResponse({
            "error": str(e)
        }, status=500)
