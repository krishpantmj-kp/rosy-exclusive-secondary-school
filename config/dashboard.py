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
    """Populate the admin dashboard with Facebook-style shortcuts, KPIs, push analytics, and recent activity."""
    push_stats = _push_device_breakdown()
    pending_messages = _safe_count("core", "ContactMessage", is_resolved=False)
    total_enquiries = _safe_count("academics", "AdmissionEnquiry")
    total_notices = _safe_count("news_events", "Notice")
    published_notices = _safe_count("news_events", "Notice", is_published=True)
    published_events = _safe_count("news_events", "Event", is_published=True)
    faculty_count = _safe_count("academics", "FacultyMember", is_published=True)
    exam_results_count = _safe_count("academics", "ExamResultNotice")
    exam_routines_count = _safe_count("academics", "ExamRoutine")

    quick_actions = [
        {
            "label": "Post Notice",
            "nepali": "सूचना राख्नुहोस्",
            "url": reverse("admin:news_events_notice_add"),
            "icon": "campaign",
            "color": "#d97706",
            "bg": "#fef3c7",
        },
        {
            "label": "Add Event",
            "nepali": "कार्यक्रम थप्नुहोस्",
            "url": reverse("admin:news_events_event_add"),
            "icon": "event",
            "color": "#7c3aed",
            "bg": "#ede9fe",
        },
        {
            "label": "Send Alert",
            "nepali": "अलर्ट पठाउनुहोस्",
            "url": reverse("admin:notifications_notificationcampaign_add"),
            "icon": "notifications_active",
            "color": "#dc2626",
            "bg": "#fee2e2",
        },
        {
            "label": "Add Photos",
            "nepali": "फोटो राख्नुहोस्",
            "url": reverse("admin:news_events_galleryalbum_add"),
            "icon": "photo_library",
            "color": "#059669",
            "bg": "#d1fae5",
        },
    ]

    shortcuts = [
        {
            "title": "Notices",
            "nepali": "सूचनाहरू",
            "url": reverse("admin:news_events_notice_changelist"),
            "icon": "campaign",
            "color": "#d97706",
            "bg": "#fef3c7",
            "badge": None,
        },
        {
            "title": "Admissions",
            "nepali": "भर्ना फारम",
            "url": reverse("admin:academics_admissionenquiry_changelist"),
            "icon": "school",
            "color": "#1877f2",
            "bg": "#e7f3ff",
            "badge": total_enquiries or None,
        },
        {
            "title": "Messages",
            "nepali": "सन्देशहरू",
            "url": reverse("admin:core_contactmessage_changelist"),
            "icon": "mail",
            "color": "#db2777",
            "bg": "#fce7f3",
            "badge": pending_messages or None,
        },
        {
            "title": "Events",
            "nepali": "कार्यक्रमहरू",
            "url": reverse("admin:news_events_event_changelist"),
            "icon": "event",
            "color": "#7c3aed",
            "bg": "#ede9fe",
            "badge": None,
        },
        {
            "title": "Exam Results",
            "nepali": "नतिजा",
            "url": reverse("admin:academics_examresultnotice_changelist"),
            "icon": "fact_check",
            "color": "#0d9488",
            "bg": "#ccfbf1",
            "badge": None,
        },
        {
            "title": "Exam Routine",
            "nepali": "परीक्षा तालिका",
            "url": reverse("admin:academics_examroutine_changelist"),
            "icon": "schedule",
            "color": "#4f46e5",
            "bg": "#eef2ff",
            "badge": None,
        },
        {
            "title": "Grade Sheets",
            "nepali": "ग्रेडसिट",
            "url": reverse("admin:academics_studentgradesheet_changelist"),
            "icon": "grading",
            "color": "#2563eb",
            "bg": "#dbeafe",
            "badge": None,
        },
        {
            "title": "Gallery",
            "nepali": "ग्यालेरी",
            "url": reverse("admin:news_events_galleryalbum_changelist"),
            "icon": "photo_library",
            "color": "#16a34a",
            "bg": "#dcfce7",
            "badge": None,
        },
        {
            "title": "Teachers & Staff",
            "nepali": "शिक्षक / कर्मचारी",
            "url": reverse("admin:academics_facultymember_changelist"),
            "icon": "groups",
            "color": "#059669",
            "bg": "#d1fae5",
            "badge": None,
        },
        {
            "title": "Downloads",
            "nepali": "डाउनलोड फाइल",
            "url": reverse("admin:news_events_downloaddocument_changelist"),
            "icon": "download",
            "color": "#0284c7",
            "bg": "#e0f2fe",
            "badge": None,
        },
        {
            "title": "Push Alerts",
            "nepali": "मोबाइल अलर्ट",
            "url": reverse("admin:notifications_notificationcampaign_changelist"),
            "icon": "send",
            "color": "#ea580c",
            "bg": "#ffedd5",
            "badge": None,
        },
        {
            "title": "School Settings",
            "nepali": "विद्यालय सेटिङ",
            "url": reverse("admin:core_schoolsettings_changelist"),
            "icon": "settings",
            "color": "#475569",
            "bg": "#f1f5f9",
            "badge": None,
        },
    ]

    kpis = [
        {
            "title": "Admission Enquiries",
            "nepali": "भर्ना सोधपुछ",
            "value": total_enquiries,
            "subtitle": "Student enquiries",
            "url": reverse("admin:academics_admissionenquiry_changelist"),
            "icon": "school",
            "accent": "#1877f2",
            "bg": "#e7f3ff",
        },
        {
            "title": "Published Notices",
            "nepali": "प्रकाशित सूचना",
            "value": published_notices,
            "subtitle": f"{total_notices} total notices",
            "url": reverse("admin:news_events_notice_changelist"),
            "icon": "campaign",
            "accent": "#d97706",
            "bg": "#fef3c7",
        },
        {
            "title": "Unread Messages",
            "nepali": "नहेरिएको सन्देश",
            "value": pending_messages,
            "subtitle": f"{_safe_count('core', 'ContactMessage')} total messages",
            "url": reverse("admin:core_contactmessage_changelist"),
            "icon": "mail",
            "accent": "#db2777",
            "bg": "#fce7f3",
        },
        {
            "title": "Active Push Devices",
            "nepali": "सक्रिय मोबाइलहरू",
            "value": push_stats["active"],
            "subtitle": f"{push_stats['total']} total subscribers",
            "url": reverse("admin:notifications_pushsubscription_changelist"),
            "icon": "notifications_active",
            "accent": "#ea580c",
            "bg": "#ffedd5",
        },
    ]

    context.update(
        {
            "dashboard_quick_actions": quick_actions,
            "dashboard_shortcuts": shortcuts,
            "dashboard_kpis": kpis,
            "push_stats": push_stats,
            "exam_results_count": exam_results_count,
            "exam_routines_count": exam_routines_count,
            "published_events_count": published_events,
            "faculty_count": faculty_count,
            "recent_enquiries": _safe_recent("academics", "AdmissionEnquiry", limit=5),
            "recent_notices": _safe_recent("news_events", "Notice", limit=5),
            "recent_messages": _safe_recent("core", "ContactMessage", limit=5),
            "recent_audits": _safe_recent("core", "AuditLog", limit=6),
        }
    )
    return context
