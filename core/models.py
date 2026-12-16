from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone


class SchoolSettings(models.Model):
    """Singleton-style configuration for Rosy Exclusive Secondary School."""

    school_name = models.CharField(max_length=200, default="Rosy Exclusive Secondary School")
    short_name = models.CharField(max_length=80, default="Rosy Exclusive")
    tagline = models.CharField(
        max_length=255,
        default="Excellence in Education, Character & Holistic Growth",
    )
    established_bs = models.CharField(max_length=20, default="2054 B.S.")
    address = models.CharField(
        max_length=255,
        default="Krishnapur-04, Kanchanpur, Mahendranagar, Nepal",
    )
    plus_code = models.CharField(max_length=60, default="VCF6+629, Krishnapur, Sudurpashchim Province 10400")
    phone = models.CharField(max_length=50, default="099-417025")
    email = models.EmailField(blank=True, help_text="Verified official school email (leave blank until verified)")
    office_hours = models.CharField(max_length=120, default="Opens 10:00 AM (Sun–Fri)")

    logo = models.ImageField(upload_to="brand/", blank=True, null=True)
    hero_image = models.ImageField(upload_to="brand/", blank=True, null=True)
    hero_headline = models.CharField(
        max_length=180,
        default="Shaping Bright Futures in Krishnapur Since 2054 B.S.",
    )
    hero_subheadline = models.TextField(
        default="Rosy Exclusive Secondary School provides a disciplined, nurturing, and academically rigorous environment in Krishnapur-04, Kanchanpur.",
    )

    about_intro = models.TextField(
        default="Established in 2054 B.S., Rosy Exclusive Secondary School is a community-trusted secondary institution in Krishnapur-04, Kanchanpur, Sudurpashchim Province, Nepal, committed to academic excellence and character formation.",
    )
    mission = models.TextField(blank=True, help_text="School mission statement (editable in CMS)")
    vision = models.TextField(blank=True, help_text="School vision statement (editable in CMS)")

    principal_name = models.CharField(max_length=120, blank=True, help_text="Verified Principal name")
    principal_title = models.CharField(max_length=120, default="Principal")
    principal_message = models.TextField(blank=True, help_text="Verified Principal's message (unpublished if blank)")
    principal_photo = models.ImageField(upload_to="brand/", blank=True, null=True)

    facebook_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    map_embed_url = models.URLField(blank=True, max_length=500)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "School Settings"
        verbose_name_plural = "School Settings"

    def __str__(self):
        return self.school_name

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class SEOMetadata(models.Model):
    """Per-page SEO metadata managed from CMS."""

    page_slug = models.SlugField(
        max_length=100,
        unique=True,
        help_text="e.g. home, about, academics, admissions, contact",
    )
    meta_title = models.CharField(max_length=160)
    meta_description = models.CharField(max_length=320)
    og_image = models.ImageField(upload_to="seo/", blank=True, null=True)
    canonical_url = models.URLField(blank=True)
    noindex = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "SEO Metadata"
        verbose_name_plural = "SEO Metadata"
        ordering = ["page_slug"]

    def __str__(self):
        return f"SEO: {self.page_slug}"


class WhyChooseItem(models.Model):
    title = models.CharField(max_length=140)
    description = models.TextField()
    icon_name = models.CharField(max_length=50, default="academic-cap")
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Why Choose Rosy Item"
        verbose_name_plural = "Why Choose Rosy Items"

    def __str__(self):
        return self.title


class CareerApplication(models.Model):
    opening = models.ForeignKey(
        "core.CareerOpening", on_delete=models.CASCADE, related_name="applications", null=True, blank=True
    )
    applicant_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField()
    cover_letter = models.TextField(blank=True)
    cv_file = models.FileField(upload_to="careers/cvs/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Career Application"
        verbose_name_plural = "Career Applications"

    def __str__(self):
        return f"{self.applicant_name} — {self.opening or 'General'}"


class StatisticItem(models.Model):
    """School statistics — unpublished by default until verified by administration."""

    label = models.CharField(max_length=100)
    value = models.CharField(max_length=40)
    suffix = models.CharField(max_length=20, blank=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Only publish verified school statistics.",
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Verified Statistic"
        verbose_name_plural = "Verified Statistics"

    def __str__(self):
        return f"{self.value}{self.suffix} — {self.label}"


class CommunityMetric(models.Model):
    label = models.CharField(max_length=100)
    value = models.CharField(max_length=40)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Community Metric"
        verbose_name_plural = "Community Metrics"

    def __str__(self):
        return f"{self.value} — {self.label}"


class CommunityDistribution(models.Model):
    title = models.CharField(max_length=100, unique=True)
    first_label = models.CharField(max_length=80)
    first_value = models.PositiveIntegerField()
    second_label = models.CharField(max_length=80)
    second_value = models.PositiveIntegerField()
    show_percentages = models.BooleanField(
        default=False,
        help_text="Show each value's percentage beside its count.",
    )
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Community Distribution"
        verbose_name_plural = "Community Distributions"

    def clean(self):
        if self.first_value + self.second_value == 0:
            raise ValidationError("At least one distribution value must be greater than zero.")

    def as_template_context(self):
        total = self.first_value + self.second_value
        if total == 0:
            raise ValidationError("At least one distribution value must be greater than zero.")

        first_share = self.first_value / total * 100
        second_share = self.second_value / total * 100
        return {
            "title": self.title,
            "first_label": self.first_label,
            "first_value": self.first_value,
            "first_percent": f"{first_share:.1f}%" if self.show_percentages else "",
            "first_width": f"{first_share:.1f}%",
            "second_label": self.second_label,
            "second_value": self.second_value,
            "second_percent": f"{second_share:.1f}%" if self.show_percentages else "",
            "second_width": f"{second_share:.1f}%",
        }

    def __str__(self):
        return self.title


class FacilityGroup(models.Model):
    title = models.CharField(max_length=100, unique=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Facilities Group"
        verbose_name_plural = "Facilities Groups"

    def __str__(self):
        return self.title


class FacilityListItem(models.Model):
    group = models.ForeignKey(FacilityGroup, on_delete=models.CASCADE, related_name="items")
    name = models.CharField(max_length=140)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Facility List Item"
        verbose_name_plural = "Facility List Items"
        constraints = [
            models.UniqueConstraint(fields=("group", "name"), name="unique_facility_group_item"),
        ]

    def __str__(self):
        return self.name


class ExtracurricularActivity(models.Model):
    title = models.CharField(max_length=160, unique=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "ECA & CCA Activity"
        verbose_name_plural = "ECA & CCA Activities"

    def __str__(self):
        return self.title


class FAQItem(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    category = models.CharField(max_length=80, default="General", db_index=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class CareerOpening(models.Model):
    title = models.CharField(max_length=160)
    department = models.CharField(max_length=100)
    employment_type = models.CharField(max_length=60, default="Full-Time")
    description = models.TextField()
    requirements = models.TextField(blank=True)
    deadline = models.DateField(blank=True, null=True)
    is_published = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Career Opening"
        verbose_name_plural = "Career Openings"

    def __str__(self):
        return self.title


class CareerApplication(models.Model):
    opening = models.ForeignKey(
        "core.CareerOpening", on_delete=models.CASCADE, related_name="applications", null=True, blank=True
    )
    applicant_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField()
    cover_letter = models.TextField(blank=True)
    cv_file = models.FileField(upload_to="careers/cvs/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Career Application"
        verbose_name_plural = "Career Applications"

    def __str__(self):
        return f"{self.applicant_name} — {self.opening or 'General'}"


class LegalPage(models.Model):
    PAGE_CHOICES = [
        ("privacy", "Privacy Policy"),
        ("terms", "Terms & Conditions"),
    ]
    slug = models.SlugField(max_length=40, unique=True, choices=PAGE_CHOICES)
    title = models.CharField(max_length=160)
    body = models.TextField()
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Legal Page"
        verbose_name_plural = "Legal Pages"

    def __str__(self):
        return self.title


class CareerApplication(models.Model):
    opening = models.ForeignKey(
        "core.CareerOpening", on_delete=models.CASCADE, related_name="applications", null=True, blank=True
    )
    applicant_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField()
    cover_letter = models.TextField(blank=True)
    cv_file = models.FileField(upload_to="careers/cvs/")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Career Application"
        verbose_name_plural = "Career Applications"

    def __str__(self):
        return f"{self.applicant_name} — {self.opening or 'General'}"


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40)
    subject = models.CharField(max_length=180)
    message = models.TextField()
    is_resolved = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Contact Message"
        verbose_name_plural = "Contact Messages"

    def __str__(self):
        return f"{self.name} — {self.subject}"


class AuditLog(models.Model):
    """Immutable administrative audit trail for compliance and security."""

    ACTION_CHOICES = [
        ("CREATE", "Create"),
        ("UPDATE", "Update"),
        ("DELETE", "Delete"),
        ("NOTIFY", "Push Notification"),
    ]
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, db_index=True)
    model_name = models.CharField(max_length=100, db_index=True)
    object_id = models.CharField(max_length=64, blank=True)
    object_repr = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-timestamp"]
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        indexes = [
            models.Index(fields=["model_name", "-timestamp"]),
        ]

    def __str__(self):
        return f"[{self.action}] {self.model_name}: {self.object_repr}"
