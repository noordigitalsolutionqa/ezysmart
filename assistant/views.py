import json
import time

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache

from .models import AssistantSettings
from .engine import generate_reply


@require_POST
@never_cache
def chat(request):

    config = AssistantSettings.objects.filter(
        is_enabled=True
    ).first()

    if not config:

        return JsonResponse(
            {'message': 'Shopping assistant is unavailable.'},
            status=503
        )

    if len(request.body) > 4096:

        return JsonResponse(
            {'message': 'Message is too large.'},
            status=400
        )

    try:

        data = json.loads(request.body)

    except (ValueError, UnicodeDecodeError):

        return JsonResponse(
            {'message': 'Invalid message format.'},
            status=400
        )

    if not isinstance(data, dict):

        return JsonResponse(
            {'message': 'Invalid request.'},
            status=400
        )

    message = data.get('message', '')

    from assistant.language import normalize_shopping_language
    if isinstance(message, str) and len(message) <= 500:
        normalized = normalize_shopping_language(message)
        if 0 < len(normalized) <= 500:
            message = normalized

    if not isinstance(message, str):

        return JsonResponse(
            {'message': 'Invalid message.'},
            status=400
        )

    message = message.strip()

    if not message or len(message) > 500:

        return JsonResponse(
            {'message': 'Enter a message of 1–500 characters.'},
            status=400
        )

    now = time.time()

    requests = request.session.get(
        'assistant_requests', []
    )

    requests = [
        timestamp for timestamp in requests
        if now - timestamp < 60
    ]

    if len(requests) >= 15:

        return JsonResponse(
            {'message': 'Please wait before sending another message.'},
            status=429
        )

    requests.append(now)

    request.session['assistant_requests'] = requests

    result = generate_reply(
        request,
        message,
        config
    )

    return JsonResponse(result)
