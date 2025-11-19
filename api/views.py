from django.views.decorators.http import require_GET, require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.http import urlencode
from django.views.decorators.csrf import csrf_exempt
from django.utils.translation import get_language
import json
import os
from dotenv import load_dotenv
load_dotenv()

from places.models import Place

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
    if not GEMINI_AVAILABLE:
        return JsonResponse({
            "error": "Google Gemini API not available. Please install google-generativeai package."
        }, status=500)
    
    try:
        data = json.loads(request.body)
        message = data.get("message", "")
        conversation_history = data.get("history", [])
        
        if not message:
            return JsonResponse({"error": "Message is required"}, status=400)
        
        # Get API key from environment or settings
        api_key = os.getenv("GEMINI_API_KEY", "")
        if not api_key:
            return JsonResponse({
                "error": "GEMINI_API_KEY not configured. Please set it in environment variables."
            }, status=500)
        
        # Configure Gemini
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Get current language
        lang = get_language()
        lang_map = {"uz": "Uzbek", "ru": "Russian", "en": "English"}
        language_name = lang_map.get(lang, "English")
        
        # Build system prompt
        system_prompt = f"""You are a helpful tourism assistant for Uzbekistan. 
Answer questions about tourism, places to visit, travel tips, culture, food, and attractions in Uzbekistan.
Respond in {language_name} language.
Be friendly, informative, and helpful. If you don't know something, say so politely.
Keep responses concise but informative."""
        
        # Build conversation
        messages = [system_prompt]
        for hist in conversation_history[-5:]:  # Keep last 5 messages for context
            if hist.get("role") == "user":
                messages.append(f"User: {hist.get('content', '')}")
            elif hist.get("role") == "assistant":
                messages.append(f"Assistant: {hist.get('content', '')}")
        
        messages.append(f"User: {message}")
        
        # Generate response
        prompt = "\n\n".join(messages)
        response = model.generate_content(prompt)
        
        return JsonResponse({
            "response": response.text,
            "language": lang
        })
        
    except Exception as e:
        return JsonResponse({
            "error": str(e)
        }, status=500)
