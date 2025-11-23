from django.views.decorators.http import require_GET, require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.utils.http import urlencode
from django.views.decorators.csrf import csrf_exempt
from django.utils.translation import get_language
import json
import os
from pathlib import Path
from dotenv import load_dotenv
import re

# Load .env from project root
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(env_path)

from places.models import Place

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


def detect_message_language(text):
    """
    Detect if the message is in English, Russian, or Uzbek.
    Returns one of: 'en', 'ru', 'uz'
    """
    # Count character types
    cyrillic_count = len(re.findall(r'[а-яА-ЯёЁ]', text))
    latin_count = len(re.findall(r'[a-zA-Z]', text))
    
    # Uzbek-specific Cyrillic characters (these characters ONLY appear in Uzbek)
    uzbek_specific = len(re.findall(r'[ғҒқҚўӯҳҲ]', text))
    
    # Russian-specific Cyrillic characters (these characters ONLY appear in Russian)
    russian_specific = len(re.findall(r'[ыЫэЭъЪ]', text))
    
    # If text has Uzbek-specific characters, it's Uzbek
    if uzbek_specific > 0:
        return 'uz'
    
    # If text has Russian-specific characters, it's Russian
    if russian_specific > 0:
        return 'ru'
    
    # If mostly cyrillic (no specific markers), use common letter frequency
    if cyrillic_count > latin_count and cyrillic_count > len(text) * 0.3:
        # Common letters in both languages: а, е, и, о, т, н, с, л, р, д, в, к, п, м, б, г, ч, ж, з, ш, х, ц, й
        # Letters that differentiate:
        # Russian uses: ы, э, ъ, ь (soft sign is ь)
        # Uzbek uses: ғ, қ, ў, ҳ, ҩ (but these are in the specific set above)
        
        # Check for soft sign (ь) which is VERY common in Russian
        soft_sign_count = len(re.findall(r'[ьЬ]', text))
        if soft_sign_count > 0:
            return 'ru'
        
        # If we have cyrillic but no clear markers, assume Russian (most common fallback)
        # User should use Uzbek-specific characters (ғ, қ, ў, ҳ) to ensure Uzbek detection
        return 'ru'
    
    # If mostly latin characters, it's English
    if latin_count > len(text) * 0.3:
        return 'en'
    
    # Default to English if no clear pattern
    return 'en'


def search_places_by_keywords(query, lang='en', limit=5):
    """
    Search for places in the database by name or keywords.
    Returns a list of relevant places with localized information.
    """
    from django.db.models import Q
    
    # Search in all name/description fields (case-insensitive)
    places = Place.objects.filter(
        Q(name_en__icontains=query) |
        Q(name_ru__icontains=query) |
        Q(name_uz__icontains=query) |
        Q(description_en__icontains=query) |
        Q(description_ru__icontains=query) |
        Q(description_uz__icontains=query) |
        Q(category__name_en__icontains=query) |
        Q(category__name_ru__icontains=query) |
        Q(category__name_uz__icontains=query)
    ).select_related('category', 'region', 'district')[:limit]
    
    results = []
    lang_code_map = {'en': 'en', 'ru': 'ru', 'uz': 'uz', 'default': 'en'}
    target_lang = lang_code_map.get(lang, 'en')
    
    for place in places:
        # Get localized content
        name = place.get_name(target_lang) if hasattr(place, 'get_name') else getattr(place, f'name_{target_lang}', place.name)
        description = place.get_description(target_lang) if hasattr(place, 'get_description') else getattr(place, f'description_{target_lang}', '')
        address = place.get_address(target_lang) if hasattr(place, 'get_address') else getattr(place, f'address_{target_lang}', '')
        
        results.append({
            'id': place.id,
            'name': name,
            'description': description[:200] if description else '',  # Truncate for brevity
            'address': address,
            'phone': place.phone or '',
            'work_hours': place.work_hours or '',
            'main_image': place.main_image.url if place.main_image else None,
            'gallery': [
                img.url if hasattr(img, 'url') else img
                for img in (place.get_gallery_images() if hasattr(place, 'get_gallery_images') else [])
            ][:3],  # Limit gallery to 3 images
            'category_name': place.category.get_name(target_lang) if place.category and hasattr(place.category, 'get_name') else str(place.category),
        })
    
    return results


@require_GET
def top_places(request):
    places = (
        Place.objects.order_by("-views_count")
        .values("id", "name", "address", "google_maps_link")
        [:5]
    )
    return JsonResponse({"results": list(places)})


@require_GET
def debug_api(request):
    """Debug endpoint to check Gemini API status"""
    api_key = os.getenv("GEMINI_API_KEY")
    return JsonResponse({
        "gemini_available": GEMINI_AVAILABLE,
        "api_key_set": bool(api_key),
        "api_key_preview": api_key[:20] + "..." if api_key else "None",
    })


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
        "gallery": [
            (img.url if hasattr(img, 'url') else img)
            for img in (place.get_gallery_images() if hasattr(place, 'get_gallery_images') else [])
        ],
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
    """Google Gemini chatbot endpoint for tourism questions with database search"""
    try:
        data = json.loads(request.body)
        message = data.get("message", "").strip()
        conversation_history = data.get("history", [])
        browser_lang = data.get("browser_lang", "en")  # Get browser language from frontend

        if not message:
            return JsonResponse({"error": "Message is required"}, status=400)

        # Detect the language of the user's message
        detected_lang = detect_message_language(message)
        
        # If detection is uncertain (ambiguous cyrillic without markers),
        # use the browser language as the source of truth
        if detected_lang == 'ru':
            # If browser is set to Uzbek and message is cyrillic (no Russian markers),
            # trust the browser setting and use Uzbek
            if browser_lang == 'uz':
                russian_specific = len(re.findall(r'[ыЫэЭъЪьЬ]', message))
                if russian_specific == 0:
                    # No Russian-specific markers, so trust browser setting
                    detected_lang = 'uz'
        
        # Search database for relevant places first
        db_results = search_places_by_keywords(message, lang=detected_lang, limit=5)
        
        api_key = os.getenv("GEMINI_API_KEY")
        
        # Debug: Log what we have
        if not api_key:
            # Try to reload .env in case it wasn't loaded at import time
            env_path = Path(__file__).resolve().parent.parent / '.env'
            load_dotenv(env_path, override=True)
            api_key = os.getenv("GEMINI_API_KEY")

        # Always try to answer with Gemini first
        if GEMINI_AVAILABLE and api_key:
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-2.5-flash')
            except Exception as config_error:
                # Provide an actionable error message when configuration fails
                err_msg = str(config_error)
                return JsonResponse({
                    "error": "LLM configuration failed",
                    "details": err_msg,
                    "response": (
                        "The AI service could not be configured. "
                        "Ensure the `GEMINI_API_KEY` environment variable is set in your .env or environment, "
                        "and that the `google.generativeai` package is installed. "
                        "Restart the server after setting the key."
                    ),
                }, status=503)

            # Map language codes to language names for the system prompt
            lang_map = {
                "uz": "Uzbek",
                "ru": "Russian",
                "en": "English"
            }
            language_name = lang_map.get(detected_lang, "English")

            # Concise and language-aware system prompt
            system_prompt = f"""You are a friendly tourism assistant for Uzbekistan.
Language: Every language.
Style: Keep answers clear, short, and easy to understand. Use simple words.
Topics: You know about tourism, attractions, and travel in Uzbekistan. Answer any question helpfully.
Format: Be conversational and engaging. Keep responses to 2-3 sentences when possible."""

            # Build conversation
            messages = [system_prompt]
            for hist in conversation_history[-5:]:
                if hist.get("role") == "user":
                    messages.append(f"User: {hist.get('content', '')}")
                elif hist.get("role") == "assistant":
                    messages.append(f"Assistant: {hist.get('content', '')}")

            messages.append(f"User: {message}")
            prompt = "\n\n".join(messages)
            
            try:
                response = model.generate_content(prompt)
                llm_response_text = response.text
            except Exception as gen_error:
                # Fail gracefully with a clear message; do not fallback to DB
                err_msg = str(gen_error)
                return JsonResponse({
                    "error": "LLM generation failed",
                    "details": err_msg,
                    "response": (
                        "Sorry, the AI service failed to generate a response. "
                        "This may be due to a network issue, invalid API key, or service outage. "
                        "Please try again later."
                    ),
                }, status=503)

            # Build response with LLM text and database results
            result = {
                "response": llm_response_text,
                "language": detected_lang,
                "source": "llm",
            }
            
            # Include database results if places were found
            if db_results:
                result['db_results'] = {
                    'data': db_results,
                    'count': len(db_results),
                }
            
            return JsonResponse(result)

        else:
            # Gemini not available or API key missing: give an actionable message
            api_key_preview = os.getenv("GEMINI_API_KEY")
            pkg_installed = GEMINI_AVAILABLE
            details = {
                "gemini_package_installed": pkg_installed,
                "api_key_set": bool(api_key_preview),
            }
            return JsonResponse({
                "error": "LLM not configured",
                "details": details,
                "response": (
                    "The AI service is not configured. To enable it: set `GEMINI_API_KEY` in your .env or environment "
                    "and install `google.generativeai`. Then restart the Django server."
                ),
            }, status=503)

    except Exception as e:
        return JsonResponse({
            "error": str(e)
        }, status=500)
