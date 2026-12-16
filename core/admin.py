from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    AuditLog,
    CareerApplication,
    CareerOpening,
    CommunityDistribution,
    CommunityMetric,
    ContactMessage,
    ExtracurricularActivity,
    FacilityGroup,
    FacilityListItem,
    FAQItem,
    LegalPage,
    SchoolSettings,
    SEOMetadata,
    StatisticItem,
    WhyChooseItem,
)

class FacilityListItemInline(TabularInline):
    model = FacilityListItem
    extra = 1


@admin.register(SchoolSettings)
class SchoolSettingsAdmin(ModelAdmin):
    fieldsets = (
        ("Identity & Branding", {"fields": ("school_name", "short_name", "tagline", "established_bs", "logo", "hero_image")}),
        ("Verified Contact & Location", {"fields": ("address", "plus_code", "phone", "email", "office_hours", "map_embed_url")}),
        ("Hero & Introduction", {"fields": ("hero_headline", "hero_subheadline", "about_intro", "mission", "vision")}),
        ("Principal's Message", {"fields": ("principal_name", "principal_title", "principal_photo", "principal_message")}),
        ("Social Links", {"fields": ("facebook_url", "youtube_url")}),
    )

    def has_add_permission(self, request):
        return not SchoolSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SEOMetadata)
class SEOMetadataAdmin(ModelAdmin):
    list_display = ("page_slug", "meta_title", "noindex", "updated_at")
    search_fields = ("page_slug", "meta_title")


@admin.register(WhyChooseItem)
class WhyChooseItemAdmin(ModelAdmin):
    list_display = ("title", "order", "is_published")
    list_editable = ("order", "is_published")


@admin.register(StatisticItem)
class StatisticItemAdmin(ModelAdmin):
    list_display = ("label", "value", "suffix", "order", "is_published")
    list_editable = ("order", "is_published")


@admin.register(CommunityMetric)
class CommunityMetricAdmin(ModelAdmin):
    list_display = ("label", "value", "order", "is_published")
    list_editable = ("order", "is_published")
    search_fields = ("label", "value")


@admin.register(CommunityDistribution)
class CommunityDistributionAdmin(ModelAdmin):
    list_display = ("title", "first_label", "first_value", "second_label", "second_value", "order", "is_published")
    list_editable = ("order", "is_published")


@admin.register(FacilityGroup)
class FacilityGroupAdmin(ModelAdmin):
    list_display = ("title", "order", "is_published")
    list_editable = ("order", "is_published")
    inlines = (FacilityListItemInline,)


@admin.register(ExtracurricularActivity)
class ExtracurricularActivityAdmin(ModelAdmin):
    list_display = ("title", "order", "is_published")
    list_editable = ("order", "is_published")
    search_fields = ("title",)


@admin.register(FAQItem)
class FAQItemAdmin(ModelAdmin):
    list_display = ("question", "category", "order", "is_published")
    list_filter = ("category", "is_published")
    list_editable = ("order", "is_published")


@admin.register(CareerOpening)
class CareerOpeningAdmin(ModelAdmin):
    list_display = ("title", "department", "employment_type", "deadline", "is_published")
    list_filter = ("is_published", "department")


@admin.register(CareerApplication)
class CareerApplicationAdmin(ModelAdmin):
    list_display = ("applicant_name", "opening", "phone", "email", "created_at")
    list_filter = ("opening", "created_at")
    readonly_fields = ("created_at",)


@admin.register(LegalPage)
class LegalPageAdmin(ModelAdmin):
    list_display = ("title", "slug", "updated_at")


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ("name", "phone", "subject", "is_resolved", "created_at")
    list_filter = ("is_resolved", "created_at")
    list_editable = ("is_resolved",)
    readonly_fields = ("name", "email", "phone", "subject", "message", "created_at")


@admin.register(AuditLog)
class AuditLogAdmin(ModelAdmin):
    list_display = ("timestamp", "user", "action", "model_name", "object_repr", "ip_address")
    list_filter = ("action", "model_name", "timestamp")
    search_fields = ("object_repr", "user__username", "ip_address")
    readonly_fields = ("user", "action", "model_name", "object_id", "object_repr", "ip_address", "timestamp")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
