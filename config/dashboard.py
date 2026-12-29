from django.apps import apps
from django.urls import reverse


def _safe_count(app_label, model_name):
    try:
        model = apps.get_model(app_label, model_name)
        return model.objects.count()
    except Exception:
        return 0


def _safe_recent(app_label, model_name, limit=5, order_by="-id"):
    try:
        model = apps.get_model(app_label, model_name)
        return list(model.objects.order_by(order_by)[:limit])
    except Exception:
        return []


def dashboard_callback(request, context):
    """Populate the admin dashboard with focused KPIs and recent activity."""
    kpis = [
        {
            "title": "Admission Enquiries",
            "value": _safe_count("academics", "AdmissionEnquiry"),
            "subtitle": "Student enquiries",
            "url": reverse("admin:academics_admissionenquiry_changelist"),
            "icon": "school",
            "accent": "#4f46e5",
            "bg": "#eef2ff",
        },
        {
            "title": "Notices",
            "value": _safe_count("news_events", "Notice"),
            "subtitle": "School announcements",
            "url": reverse("admin:news_events_notice_changelist"),
            "icon": "campaign",
            "accent": "#d97706",
            "bg": "#fef3c7",
        },
        {
            "title": "Events",
            "value": _safe_count("news_events", "Event"),
            "subtitle": "Calendar & activities",
            "url": reverse("admin:news_events_event_changelist"),
            "icon": "event",
            "accent": "#7c3aed",
            "bg": "#ede9fe",
        },
        {
            "title": "Contact Messages",
            "value": _safe_count("core", "ContactMessage"),
            "subtitle": "Parent & visitor inbox",
            "url": reverse("admin:core_contactmessage_changelist"),
            "icon": "mail",
            "accent": "#db2777",
            "bg": "#fce7f3",
        },
        {
            "title": "Faculty & Staff",
            "value": _safe_count("academics", "FacultyMember"),
            "subtitle": "Teachers & team",
            "url": reverse("admin:academics_facultymember_changelist"),
            "icon": "groups",
            "accent": "#059669",
            "bg": "#d1fae5",
        },
        {
            "title": "Push Subscribers",
            "value": _safe_count("notifications", "PushSubscription"),
            "subtitle": "Devices receiving alerts",
            "url": reverse("admin:notifications_pushsubscription_changelist"),
            "icon": "notifications_active",
            "accent": "#ea580c",
            "bg": "#ffedd5",
        },
    ]

    context.update(
        {
            "dashboard_kpis": kpis,
            "recent_enquiries": _safe_recent("academics", "AdmissionEnquiry", limit=5),
            "recent_notices": _safe_recent("news_events", "Notice", limit=5),
            "recent_messages": _safe_recent("core", "ContactMessage", limit=5),
        }
    )
    return context
