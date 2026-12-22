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
    """Populate the admin dashboard with live KPIs and recent activity."""
    kpis = [
        {
            "title": "Admission Enquiries",
            "value": _safe_count("academics", "AdmissionEnquiry"),
            "subtitle": "Total student enquiries",
            "url": reverse("admin:academics_admissionenquiry_changelist"),
            "color": "#4f46e5",
            "bg": "#eef2ff",
        },
        {
            "title": "Academic Programs",
            "value": _safe_count("academics", "AcademicProgram"),
            "subtitle": "Active courses & levels",
            "url": reverse("admin:academics_academicprogram_changelist"),
            "color": "#0284c7",
            "bg": "#e0f2fe",
        },
        {
            "title": "Faculty & Staff",
            "value": _safe_count("academics", "FacultyMember"),
            "subtitle": "Teachers & team members",
            "url": reverse("admin:academics_facultymember_changelist"),
            "color": "#059669",
            "bg": "#d1fae5",
        },
        {
            "title": "Notices & News",
            "value": _safe_count("news_events", "Notice"),
            "subtitle": "Published announcements",
            "url": reverse("admin:news_events_notice_changelist"),
            "color": "#d97706",
            "bg": "#fef3c7",
        },
        {
            "title": "Upcoming Events",
            "value": _safe_count("news_events", "Event"),
            "subtitle": "School calendar events",
            "url": reverse("admin:news_events_event_changelist"),
            "color": "#7c3aed",
            "bg": "#ede9fe",
        },
        {
            "title": "Contact Messages",
            "value": _safe_count("core", "ContactMessage"),
            "subtitle": "Inbox messages",
            "url": reverse("admin:core_contactmessage_changelist"),
            "color": "#db2777",
            "bg": "#fce7f3",
        },
        {
            "title": "Gallery Albums",
            "value": _safe_count("news_events", "GalleryAlbum"),
            "subtitle": "Photo collections",
            "url": reverse("admin:news_events_galleryalbum_changelist"),
            "color": "#0d9488",
            "bg": "#ccfbf1",
        },
        {
            "title": "Push Subscribers",
            "value": _safe_count("notifications", "PushSubscription"),
            "subtitle": "Alert subscribers",
            "url": reverse("admin:notifications_pushsubscription_changelist"),
            "color": "#ea580c",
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
