import threading

from django.contrib import admin
from django.db import transaction
from unfold.admin import ModelAdmin, TabularInline

from notifications.models import NotificationCampaign
from notifications.tasks import send_campaign_notifications

from .models import DownloadDocument, Event, GalleryAlbum, GalleryImage, Notice


class GalleryImageInline(TabularInline):
    model = GalleryImage
    extra = 2


@admin.register(Notice)
class NoticeAdmin(ModelAdmin):
    list_display = ("title", "category", "has_attachment", "is_pinned", "is_published", "published_at")
    list_filter = ("category", "is_pinned", "is_published")
    list_editable = ("is_pinned", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "summary")
    list_per_page = 25
    actions = ["publish_and_notify", "unpublish_notices"]

    @admin.display(description="Attachment", boolean=True)
    def has_attachment(self, obj):
        return bool(obj.attachment)

    def _trigger_notice_push(self, obj):
        campaign = NotificationCampaign.objects.create(
            title=obj.title[:140],
            body=(obj.summary or "New notice published on Rosy Exclusive Secondary School.")[:240],
            url=f"/notices/{obj.slug}/" if obj.slug else "/notices/",
        )
        transaction.on_commit(
            lambda cid=campaign.id: threading.Thread(
                target=send_campaign_notifications,
                args=(cid,),
                daemon=True,
            ).start()
        )

    def save_model(self, request, obj, form, change):
        was_published = False
        if change and obj.pk:
            was_published = Notice.objects.filter(pk=obj.pk, is_published=True).exists()
        super().save_model(request, obj, form, change)
        if obj.is_published and (not change or not was_published):
            self._trigger_notice_push(obj)

    @admin.action(description="Publish selected notices & send push alert")
    def publish_and_notify(self, request, queryset):
        for obj in queryset.filter(is_published=False):
            obj.is_published = True
            obj.save(update_fields=["is_published"])
            self._trigger_notice_push(obj)

    @admin.action(description="Unpublish selected notices")
    def unpublish_notices(self, request, queryset):
        queryset.update(is_published=False)


@admin.register(Event)
class EventAdmin(ModelAdmin):
    list_display = ("title", "start_date", "location", "is_published")
    list_filter = ("is_published", "start_date")
    list_editable = ("is_published",)
    prepopulated_fields = {"slug": ("title",)}


@admin.register(GalleryAlbum)
class GalleryAlbumAdmin(ModelAdmin):
    list_display = ("title", "is_published", "created_at")
    list_filter = ("is_published",)
    prepopulated_fields = {"slug": ("title",)}
    inlines = [GalleryImageInline]


@admin.register(DownloadDocument)
class DownloadDocumentAdmin(ModelAdmin):
    list_display = ("title", "category", "is_published", "uploaded_at")
    list_filter = ("category", "is_published")
    list_editable = ("is_published",)
