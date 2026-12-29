from django.apps import apps
from django.urls import reverse


def _safe_count(app_label, model_name, **filters):
    try:
        model = apps.get_model(app_label, model_name)
        qs = model.objects.all()
        if filters:
            qs = qs.filter(**filters)
        return qs.count()
    except Exception:
        return 0


def _safe_recent(app_label, model_name, limit=5, order_by="-id"):
    try:
        model = apps.get_model(app_label, model_name)
        return list(model.objects.order_by(order_by)[:limit])
    except Exception:
        return []


def _push_device_breakdown():
    """Return active/expired and Android/iOS/Desktop breakdown for push subscribers."""
    stats = {"total": 0, "active": 0, "expired": 0, "android": 0, "ios": 0, "desktop": 0}
    try:
        PushSubscription = apps.get_model("notifications", "PushSubscription")
        for sub in PushSubscription.objects.only("is_active", "user_agent"):
            stats["total"] += 1
            if sub.is_active:
                stats["active"] += 1
            else:
                stats["expired"] += 1
            ua = (sub.user_agent or "").lower()
            if "android" in ua:
                stats["android"] += 1
            elif "iphone" in ua or "ipad" in ua or "ipod" in ua:
                stats["ios"] += 1
            else:
                stats["desktop"] += 1
    except Exception:
        pass
    return stats


def dashboard_callback(request, context):
    """Populate the admin dashboard with focused KPIs, push analytics, and recent activity."""
    push_stats = _push_device_breakdown()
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
            "title": "Published Notices",
            "value": _safe_count("news_events", "Notice", is_published=True),
            "subtitle": f"{_safe_count('news_events', 'Notice')} total notices",
            "url": reverse("admin:news_events_notice_changelist"),
            "icon": "campaign",
            "accent": "#d97706",
            "bg": "#fef3c7",
        },
        {
            "title": "Upcoming Events",
            "value": _safe_count("news_events", "Event", is_published=True),
            "subtitle": "School calendar",
            "url": reverse("admin:news_events_event_changelist"),
            "icon": "event",
            "accent": "#7c3aed",
            "bg": "#ede9fe",
        },
        {
            "title": "Contact Messages",
            "value": _safe_count("core", "ContactMessage", is_resolved=False),
            "subtitle": f"{_safe_count('core', 'ContactMessage')} total messages",
            "url": reverse("admin:core_contactmessage_changelist"),
            "icon": "mail",
            "accent": "#db2777",
            "bg": "#fce7f3",
        },
        {
            "title": "Faculty & Staff",
            "value": _safe_count("academics", "FacultyMember", is_published=True),
            "subtitle": "Teachers & team",
            "url": reverse("admin:academics_facultymember_changelist"),
            "icon": "groups",
            "accent": "#059669",
            "bg": "#d1fae5",
        },
        {
            "title": "Active Push Devices",
            "value": push_stats["active"],
            "subtitle": f"{push_stats['expired']} expired · {push_stats['total']} total",
            "url": reverse("admin:notifications_pushsubscription_changelist"),
            "icon": "notifications_active",
            "accent": "#ea580c",
            "bg": "#ffedd5",
        },
    ]

    context.update(
        {
            "dashboard_kpis": kpis,
            "push_stats": push_stats,
            "recent_enquiries": _safe_recent("academics", "AdmissionEnquiry", limit=5),
            "recent_notices": _safe_recent("news_events", "Notice", limit=5),
            "recent_messages": _safe_recent("core", "ContactMessage", limit=5),
            "recent_audits": _safe_recent("core", "AuditLog", limit=6),
        }
    )
    return context
