from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from news_events.models import Notice


class StaticViewSitemap(Sitemap):
    priority = 0.8
    changefreq = "weekly"

    def items(self):
        return [
            "home",
            "about",
            "academics",
            "exam_routines",
            "exam_results",
            "faculty",
            "facilities",
            "admissions",
            "events",
            "gallery",
            "notices",
            "achievements",
            "downloads",
            "faq",
            "careers",
            "contact",
            "privacy",
            "terms",
        ]

    def location(self, item):
        return reverse(item)


class NoticeSitemap(Sitemap):
    changefreq = "daily"
    priority = 0.7

    def items(self):
        return Notice.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.published_at

    def location(self, obj):
        return reverse("notice_detail", kwargs={"slug": obj.slug})
