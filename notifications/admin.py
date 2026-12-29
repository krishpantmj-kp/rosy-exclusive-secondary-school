from django.contrib import admin, messages
from unfold.admin import ModelAdmin

from core.models import AuditLog
from .models import NotificationCampaign, NotificationDeliveryLog, PushSubscription
from .tasks import send_campaign_notifications


@admin.register(PushSubscription)
class PushSubscriptionAdmin(ModelAdmin):
    list_display = ("device_platform", "endpoint_short", "is_active", "failure_count", "created_at")
    list_filter = ("is_active",)
    search_fields = ("endpoint", "user_agent")
    readonly_fields = ("endpoint", "p256dh", "auth", "user_agent", "created_at", "updated_at")
    list_per_page = 30

    @admin.display(description="Platform")
    def device_platform(self, obj):
        ua = (obj.user_agent or "").lower()
        if "android" in ua:
            return "Android"
        if "iphone" in ua or "ipad" in ua or "ipod" in ua:
            return "iOS PWA"
        return "Desktop"

    @admin.display(description="Endpoint")
    def endpoint_short(self, obj):
        return obj.endpoint[:65]


@admin.register(NotificationCampaign)
class NotificationCampaignAdmin(ModelAdmin):
    list_display = ("title", "topic", "status", "total_targets", "sent_count", "failed_count", "created_at", "sent_at")
    list_filter = ("status", "topic")
    readonly_fields = ("status", "total_targets", "sent_count", "failed_count", "created_by", "created_at", "sent_at")
    actions = ["dispatch_push_notifications"]

    def save_model(self, request, obj, form, change):
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    @admin.action(description="Send Push Notification to Active Subscribers")
    def dispatch_push_notifications(self, request, queryset):
        queued = 0
        for campaign in queryset:
            if campaign.status in ("draft", "failed"):
                campaign.status = "queued"
                campaign.save(update_fields=["status"])
                send_campaign_notifications.delay(campaign.id)
                AuditLog.objects.create(
                    user=request.user,
                    action="NOTIFY",
                    model_name="NotificationCampaign",
                    object_id=str(campaign.id),
                    object_repr=campaign.title,
                    ip_address=request.META.get("REMOTE_ADDR"),
                )
                queued += 1
        self.message_user(request, f"Queued {queued} notification campaign(s) for delivery.", level=messages.SUCCESS)


@admin.register(NotificationDeliveryLog)
class NotificationDeliveryLogAdmin(ModelAdmin):
    list_display = ("campaign", "subscription", "status", "attempt_count", "http_status", "attempted_at")
    list_filter = ("status", "http_status")
    readonly_fields = ("campaign", "subscription", "status", "attempt_count", "http_status", "error_message", "attempted_at")
