"""
Django settings for Rosy Exclusive Secondary School.
Supports SQLite locally and PostgreSQL in production via DATABASE_URL.
"""
import os
from pathlib import Path
from urllib.parse import urlparse
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DJANGO_ENV = os.getenv("DJANGO_ENV", "development")
IS_PRODUCTION = DJANGO_ENV.lower() == "production"
IS_PRODUCTION = DJANGO_ENV == "production"
DEBUG = os.getenv("DEBUG", "False" if IS_PRODUCTION else "True").lower() in ("true", "1", "yes")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-insecure-key-change-in-production")

ALLOWED_HOSTS = [
    h.strip() for h in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1,.ngrok-free.dev").split(",") if h.strip()
]
if not IS_PRODUCTION and ".ngrok-free.dev" not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(".ngrok-free.dev")
for _host in (
    ".vercel.app",
    "rosy-exclusive-secondary-school.vercel.app",
    "rosyexclusive.edu.np",
    "www.rosyexclusive.edu.np",
    "localhost",
    "127.0.0.1",
):
    if _host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_host)

RENDER_EXTERNAL_HOSTNAME = os.getenv("RENDER_EXTERNAL_HOSTNAME", "").strip()
if RENDER_EXTERNAL_HOSTNAME and RENDER_EXTERNAL_HOSTNAME not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)

CUSTOM_DOMAIN = os.getenv("CUSTOM_DOMAIN", "").strip()
if CUSTOM_DOMAIN:
    for host in (CUSTOM_DOMAIN, f"www.{CUSTOM_DOMAIN}"):
        if host not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(host)

CSRF_TRUSTED_ORIGINS = [
    o.strip() for o in os.getenv("CSRF_TRUSTED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000,https://*.ngrok-free.dev").split(",") if o.strip()
]
if not IS_PRODUCTION and "https://*.ngrok-free.dev" not in CSRF_TRUSTED_ORIGINS:
    CSRF_TRUSTED_ORIGINS.append("https://*.ngrok-free.dev")
for _origin in (
    "https://*.vercel.app",
    "https://rosy-exclusive-secondary-school.vercel.app",
    "https://rosyexclusive.edu.np",
    "https://www.rosyexclusive.edu.np",
):
    if _origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_origin)
if RENDER_EXTERNAL_HOSTNAME:
    origin = f"https://{RENDER_EXTERNAL_HOSTNAME}"
    if origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(origin)
if CUSTOM_DOMAIN:
    for origin in (f"https://{CUSTOM_DOMAIN}", f"https://www.{CUSTOM_DOMAIN}"):
        if origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(origin)

SITE_URL = os.getenv("SITE_URL", f"https://{CUSTOM_DOMAIN}" if CUSTOM_DOMAIN else "http://127.0.0.1:8000").rstrip("/")

INSTALLED_APPS = [
    "unfold",
    "unfold.contrib.filters",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    # Local apps
    "core.apps.CoreConfig",
    "academics.apps.AcademicsConfig",
    "news_events.apps.NewsEventsConfig",
    "notifications.apps.NotificationsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "core.middleware.SecurityHeadersMiddleware",
    "core.middleware.AuditContextMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "core.context_processors.school_context",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

# Dynamic Database: SQLite locally, PostgreSQL (Supabase) in production
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
if DATABASE_URL:
    parsed = urlparse(DATABASE_URL)
    db_options = {"connect_timeout": 10}
    if os.getenv("DB_SSL_REQUIRE", "True" if IS_PRODUCTION else "False").lower() in ("true", "1", "yes"):
        db_options["sslmode"] = "require"
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": parsed.path.lstrip("/"),
            "USER": parsed.username or "",
            "PASSWORD": parsed.password or "",
            "HOST": parsed.hostname or "localhost",
            "PORT": str(6543 if (os.getenv("VERCEL") and parsed.hostname and "pooler.supabase.com" in parsed.hostname and (parsed.port or 5432) == 5432) else (parsed.port or 5432)),
            "CONN_MAX_AGE": 0 if os.getenv("VERCEL") else int(os.getenv("DB_CONN_MAX_AGE", "600")),
            "ATOMIC_REQUESTS": True,
            "OPTIONS": db_options,
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
            "OPTIONS": {"timeout": 20},
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

MEDIA_URL = "/media/"
MEDIA_ROOT = Path("/tmp/media") if os.getenv("VERCEL") else BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Security Settings
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"
SECURE_SSL_REDIRECT = os.getenv("SECURE_SSL_REDIRECT", "True" if IS_PRODUCTION else "False").lower() == "true"
SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "True" if IS_PRODUCTION else "False").lower() == "true"
CSRF_COOKIE_SECURE = os.getenv("CSRF_COOKIE_SECURE", "True" if IS_PRODUCTION else "False").lower() == "true"
SECURE_HSTS_SECONDS = int(os.getenv("SECURE_HSTS_SECONDS", "31536000" if IS_PRODUCTION else "0"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = IS_PRODUCTION
SECURE_HSTS_PRELOAD = IS_PRODUCTION
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# Web Push (VAPID)
VAPID_PUBLIC_KEY = os.getenv("VAPID_PUBLIC_KEY", "")
VAPID_PRIVATE_KEY = os.getenv("VAPID_PRIVATE_KEY", "")
VAPID_ADMIN_EMAIL = os.getenv("VAPID_ADMIN_EMAIL", "mailto:admin@rosyschool.edu.np")

# Celery & Redis
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
CELERY_TASK_ALWAYS_EAGER = os.getenv("CELERY_TASK_ALWAYS_EAGER", "True").lower() == "true"
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE

from django.urls import reverse_lazy

# Unfold Admin Theme
UNFOLD = {
    "DASHBOARD_CALLBACK": "config.dashboard.dashboard_callback",
    "SITE_TITLE": "Rosy Exclusive Secondary School CMS",
    "SITE_HEADER": "Rosy Exclusive CMS",
    "SITE_SUBHEADER": "Krishnapur-04, Kanchanpur",
    "SITE_URL": "/",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "primary": {
            "50": "238 242 255",
            "100": "224 231 255",
            "200": "199 210 254",
            "300": "165 180 252",
            "400": "129 140 248",
            "500": "79 70 229",
            "600": "67 56 202",
            "700": "55 48 163",
            "800": "49 46 129",
            "900": "30 27 75",
            "950": "15 23 42",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": "Overview",
                "separator": False,
                "items": [
                    {
                        "title": "Dashboard",
                        "icon": "dashboard",
                        "link": reverse_lazy("admin:index"),
                    },
                ],
            },
            {
                "title": "Notices & Push Alerts",
                "separator": True,
                "items": [
                    {
                        "title": "Notices",
                        "icon": "campaign",
                        "link": reverse_lazy("admin:news_events_notice_changelist"),
                    },
                    {
                        "title": "Events & Calendar",
                        "icon": "event",
                        "link": reverse_lazy("admin:news_events_event_changelist"),
                    },
                    {
                        "title": "Push Campaigns",
                        "icon": "notifications_active",
                        "link": reverse_lazy("admin:notifications_notificationcampaign_changelist"),
                    },
                    {
                        "title": "Push Subscribers",
                        "icon": "devices",
                        "link": reverse_lazy("admin:notifications_pushsubscription_changelist"),
                    },
                    {
                        "title": "Delivery Logs",
                        "icon": "receipt_long",
                        "link": reverse_lazy("admin:notifications_notificationdeliverylog_changelist"),
                    },
                ],
            },
            {
                "title": "Academics & Exams",
                "separator": True,
                "items": [
                    {
                        "title": "Exam Routines",
                        "icon": "calendar_month",
                        "link": reverse_lazy("admin:academics_examroutine_changelist"),
                    },
                    {
                        "title": "Examinations & Import",
                        "icon": "fact_check",
                        "link": reverse_lazy("admin:academics_examination_changelist"),
                    },
                    {
                        "title": "Student Grade Sheets",
                        "icon": "grading",
                        "link": reverse_lazy("admin:academics_studentgradesheet_changelist"),
                    },
                    {
                        "title": "Academic Programs",
                        "icon": "menu_book",
                        "link": reverse_lazy("admin:academics_academicprogram_changelist"),
                    },
                    {
                        "title": "Faculty & Staff",
                        "icon": "groups",
                        "link": reverse_lazy("admin:academics_facultymember_changelist"),
                    },
                ],
            },
            {
                "title": "Website Content",
                "separator": True,
                "items": [
                    {
                        "title": "School Settings & Hero",
                        "icon": "tune",
                        "link": reverse_lazy("admin:core_schoolsettings_changelist"),
                    },
                    {
                        "title": "Gallery Albums",
                        "icon": "photo_library",
                        "link": reverse_lazy("admin:news_events_galleryalbum_changelist"),
                    },
                    {
                        "title": "Facilities",
                        "icon": "apartment",
                        "link": reverse_lazy("admin:academics_facility_changelist"),
                    },
                    {
                        "title": "Achievements & Awards",
                        "icon": "emoji_events",
                        "link": reverse_lazy("admin:academics_achievement_changelist"),
                    },
                    {
                        "title": "Testimonials",
                        "icon": "format_quote",
                        "link": reverse_lazy("admin:academics_testimonial_changelist"),
                    },
                    {
                        "title": "Downloads & Forms",
                        "icon": "download",
                        "link": reverse_lazy("admin:news_events_downloaddocument_changelist"),
                    },
                ],
            },
            {
                "title": "Admissions & Inbox",
                "separator": True,
                "items": [
                    {
                        "title": "Admission Enquiries",
                        "icon": "school",
                        "link": reverse_lazy("admin:academics_admissionenquiry_changelist"),
                    },
                    {
                        "title": "Contact Messages",
                        "icon": "mail",
                        "link": reverse_lazy("admin:core_contactmessage_changelist"),
                    },
                    {
                        "title": "Career Applications",
                        "icon": "work",
                        "link": reverse_lazy("admin:core_careerapplication_changelist"),
                    },
                ],
            },
            {
                "title": "System & Security",
                "separator": True,
                "items": [
                    {
                        "title": "SEO Metadata",
                        "icon": "search",
                        "link": reverse_lazy("admin:core_seometadata_changelist"),
                    },
                    {
                        "title": "Audit Logs",
                        "icon": "history",
                        "link": reverse_lazy("admin:core_auditlog_changelist"),
                    },
                    {
                        "title": "Staff Users",
                        "icon": "manage_accounts",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                    },
                    {
                        "title": "Roles & Permissions",
                        "icon": "admin_panel_settings",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                ],
            },
        ],
    },
}

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {"format": "[{levelname}] {asctime} {name}: {message}", "style": "{"},
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
    },
    "root": {"handlers": ["console"], "level": "INFO"},
}
