from django.conf import settings
from django.db import models


class PushSubscription(models.Model):
    endpoint = models.URLField(max_length=500, unique=True)
    p256dh = models.CharField(max_length=255)
    auth = models.CharField(max_length=255)
    user_agent = models.CharField(max_length=255, blank=True)
    topics = models.JSONField(default=list, blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    failure_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Push Subscription"
        verbose_name_plural = "Push Subscriptions"

    def __str__(self):
        status = "Active" if self.is_active else "Inactive"
        return f"[{status}] {self.endpoint[:60]}..."


class NotificationCampaign(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("queued", "Queued"),
        ("sending", "Sending"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]
    TOPIC_CHOICES = [
        ("all", "All Subscribers"),
        ("notices", "School Notices"),
        ("admissions", "Admissions"),
        ("events", "Events"),
    ]
    title = models.CharField(max_length=120)
    body = models.CharField(max_length=240)
    url = models.CharField(max_length=300, default="/notices/")
    topic = models.CharField(max_length=30, choices=TOPIC_CHOICES, default="all", db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft", db_index=True)
    total_targets = models.PositiveIntegerField(default=0)
    sent_count = models.PositiveIntegerField(default=0)
    failed_count = models.PositiveIntegerField(default=0)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notification_campaigns",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Notification Campaign"
        verbose_name_plural = "Notification History & Composer"

    def __str__(self):
        return f"{self.title} ({self.status})"


class NotificationDeliveryLog(models.Model):
    STATUS_CHOICES = [
        ("sent", "Sent"),
        ("failed", "Failed"),
        ("expired", "Expired (404/410)"),
    ]
    campaign = models.ForeignKey(
        NotificationCampaign,
        on_delete=models.CASCADE,
        related_name="delivery_logs",
    )
    subscription = models.ForeignKey(
        PushSubscription,
        on_delete=models.CASCADE,
        related_name="delivery_logs",
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, db_index=True)
    attempt_count = models.PositiveIntegerField(default=1)
    http_status = models.PositiveIntegerField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    attempted_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("campaign", "subscription")
        ordering = ["-attempted_at"]
        verbose_name = "Delivery Attempt Log"
        verbose_name_plural = "Delivery Attempt Logs"

    def __str__(self):
        return f"Campaign #{self.campaign_id} -> Sub #{self.subscription_id} ({self.status})"
