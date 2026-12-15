import json
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django_ratelimit.decorators import ratelimit

from .models import PushSubscription


@require_POST
@ratelimit(key="ip", rate="20/m", block=True)
def subscribe_push(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
        endpoint = data.get("endpoint", "").strip()
        keys = data.get("keys", {})
        p256dh = keys.get("p256dh", "").strip()
        auth = keys.get("auth", "").strip()
        topics = data.get("topics", ["notices", "admissions", "events"])
    except (ValueError, AttributeError):
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)

    if not endpoint or not p256dh or not auth:
        return JsonResponse({"error": "Missing subscription keys"}, status=400)

    sub, created = PushSubscription.objects.update_or_create(
        endpoint=endpoint,
        defaults={
            "p256dh": p256dh,
            "auth": auth,
            "topics": topics if isinstance(topics, list) else ["notices"],
            "user_agent": request.META.get("HTTP_USER_AGENT", "")[:255],
            "is_active": True,
            "failure_count": 0,
        },
    )
    return JsonResponse({"status": "subscribed", "created": created, "id": sub.id})


@require_POST
@ratelimit(key="ip", rate="20/m", block=True)
def unsubscribe_push(request):
    try:
        data = json.loads(request.body.decode("utf-8"))
        endpoint = data.get("endpoint", "").strip()
    except (ValueError, AttributeError):
        return JsonResponse({"error": "Invalid JSON payload"}, status=400)

    if not endpoint:
        return JsonResponse({"error": "Endpoint required"}, status=400)

    updated = PushSubscription.objects.filter(endpoint=endpoint).update(is_active=False)
    return JsonResponse({"status": "unsubscribed", "updated": updated > 0})
