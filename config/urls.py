from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path

from core import views
from core.sitemaps import NoticeSitemap, StaticViewSitemap
from notifications.views import subscribe_push, unsubscribe_push

sitemaps = {
    "static": StaticViewSitemap,
    "notices": NoticeSitemap,
}

urlpatterns = [
    path("admin/", admin.site.urls),
    # Core 16 pages
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("academics/", views.academics, name="academics"),
    path("academics/<slug:slug>/", views.program_detail, name="program_detail"),
    path("exam-routines/", views.exam_routines, name="exam_routines"),
    path("exam-results/", views.exam_results, name="exam_results"),
    path("faculty/", views.faculty, name="faculty"),
    path("facilities/", views.facilities, name="facilities"),
    path("admissions/", views.admissions, name="admissions"),
    path("events/", views.events, name="events"),
    path("gallery/", views.gallery, name="gallery"),
    path("notices/", views.notices, name="notices"),
    path("notices/<slug:slug>/", views.notice_detail, name="notice_detail"),
    path("achievements/", views.achievements, name="achievements"),
    path("downloads/", views.downloads, name="downloads"),
    path("faq/", views.faq, name="faq"),
    path("careers/", views.careers, name="careers"),
    path("contact/", views.contact, name="contact"),
    path("privacy-policy/", views.legal_page, {"slug": "privacy"}, name="privacy"),
    path("terms/", views.legal_page, {"slug": "terms"}, name="terms"),
    # PWA & SEO
    path("offline/", views.offline, name="offline"),
    path("manifest.json", views.manifest_json, name="manifest_json"),
    path("sw.js", views.service_worker, name="service_worker"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="django.contrib.sitemaps.views.sitemap"),
    # Web Push API
    path("api/push/subscribe/", subscribe_push, name="push_subscribe"),
    path("api/push/unsubscribe/", unsubscribe_push, name="push_unsubscribe"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
