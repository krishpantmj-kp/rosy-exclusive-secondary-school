from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import logging
from celery import shared_task
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from pywebpush import WebPushException, webpush

from .models import NotificationCampaign, NotificationDeliveryLog, PushSubscription

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def send_campaign_notifications(self, campaign_id: int):
    """
    Sends Web Push notifications for a campaign in batches with:
    - Duplicate-send prevention (via NotificationDeliveryLog)
    - Expired subscription cleanup (HTTP 404 / 410)
    - Controlled retry backoff on transient errors
    """
    campaign = NotificationCampaign.objects.filter(pk=campaign_id).first()
    if not campaign:
        return

    if not settings.VAPID_PRIVATE_KEY or not settings.VAPID_PUBLIC_KEY:
        campaign.status = "failed"
        campaign.save(update_fields=["status"])
        logger.error("VAPID keys are not configured.")
        return

    campaign.status = "sending"
    campaign.save(update_fields=["status"])

    already_sent_ids = set(
        NotificationDeliveryLog.objects.filter(campaign=campaign, status="sent").values_list(
            "subscription_id", flat=True
        )
    )

    qs = PushSubscription.objects.filter(is_active=True).exclude(id__in=already_sent_ids)
    if campaign.topic != "all":
        # Filter in Python for cross-DB (SQLite & Postgres) compatibility
        subs = [s for s in qs if not s.topics or campaign.topic in s.topics]
    else:
        subs = list(qs)

    campaign.total_targets = len(subs)
    campaign.save(update_fields=["total_targets"])

    payload = json.dumps(
        {
            "title": campaign.title,
            "body": campaign.body,
            "url": campaign.url or "/",
            "icon": "/static/icons/icon-192x192.png",
            "badge": "/static/icons/icon-192x192.png",
        }
    )

    sent_count = 0
    failed_count = 0

    def _send_one(sub):
        try:
            webpush(
                subscription_info={
                    "endpoint": sub.endpoint,
                    "keys": {"p256dh": sub.p256dh, "auth": sub.auth},
                },
                data=payload,
                vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims={"sub": settings.VAPID_ADMIN_EMAIL},
                headers={"Urgency": "high"},
                ttl=86400,
                timeout=8,
            )
            return sub, True, 201, ""
        except WebPushException as exc:
            status_code = exc.response.status_code if exc.response is not None else None
            return sub, False, status_code, str(exc)[:500]
        except Exception as exc:
            return sub, False, None, str(exc)[:500]

    results = []
    if subs:
        with ThreadPoolExecutor(max_workers=min(10, len(subs))) as pool:
            futures = [pool.submit(_send_one, sub) for sub in subs]
            for fut in as_completed(futures):
                results.append(fut.result())

    for sub, ok, status_code, err_msg in results:
        log, _ = NotificationDeliveryLog.objects.get_or_create(
            campaign=campaign,
            subscription=sub,
            defaults={"status": "failed", "attempt_count": 0},
        )
        if log.status == "sent":
            continue

        if ok:
            with transaction.atomic():
                log.status = "sent"
                log.http_status = 201
                log.attempt_count += 1
                log.error_message = ""
                log.save()
                if sub.failure_count > 0:
                    sub.failure_count = 0
                    sub.save(update_fields=["failure_count"])
            sent_count += 1
        else:
            with transaction.atomic():
                log.attempt_count += 1
                log.http_status = status_code
                log.error_message = err_msg
                if status_code in (404, 410):
                    log.status = "expired"
                    sub.is_active = False
                    sub.save(update_fields=["is_active"])
                else:
                    log.status = "failed"
                    sub.failure_count += 1
                    if sub.failure_count >= 5:
                        sub.is_active = False
                    sub.save(update_fields=["failure_count", "is_active"])
                log.save()
            failed_count += 1

    campaign.sent_count += sent_count
    campaign.failed_count = failed_count
    campaign.status = "completed"
    campaign.sent_at = timezone.now()
    campaign.save(update_fields=["sent_count", "failed_count", "status", "sent_at"])
