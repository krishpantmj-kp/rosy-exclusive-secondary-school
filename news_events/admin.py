from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import DownloadDocument, Event, GalleryAlbum, GalleryImage, Notice


class GalleryImageInline(TabularInline):
    model = GalleryImage
    extra = 2


@admin.register(Notice)
class NoticeAdmin(ModelAdmin):
    list_display = ("title", "category", "is_pinned", "is_published", "published_at")
    list_filter = ("category", "is_pinned", "is_published")
    list_editable = ("is_pinned", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "summary")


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
