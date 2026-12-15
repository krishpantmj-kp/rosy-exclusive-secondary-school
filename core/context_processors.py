from django.conf import settings
from django.utils import timezone
from .models import SchoolSettings


def school_context(request):
    return {
        "school": SchoolSettings.get_solo(),
        "vapid_public_key": settings.VAPID_PUBLIC_KEY,
        "current_year": timezone.now().year,
    }
