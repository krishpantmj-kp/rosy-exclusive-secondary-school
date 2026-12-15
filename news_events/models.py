from django.db import models
from django.utils import timezone


class Notice(models.Model):
    CATEGORY_CHOICES = [
        ("general", "General Notice"),
        ("academic", "Academic"),
        ("exam", "Examination"),
        ("admission", "Admission"),
        ("holiday", "Holiday"),
    ]
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="general", db_index=True)
    summary = models.CharField(max_length=280)
    body = models.TextField()
    attachment = models.FileField(upload_to="notices/", blank=True, null=True)
    is_pinned = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)
    published_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ["-is_pinned", "-published_at"]
        verbose_name = "News & Notice"
        verbose_name_plural = "News & Notices"
        indexes = [
            models.Index(fields=["is_published", "-published_at"]),
        ]

    def __str__(self):
        return self.title


class Event(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    start_date = models.DateTimeField(db_index=True)
    end_date = models.DateTimeField(blank=True, null=True)
    location = models.CharField(max_length=160, default="School Campus, Krishnapur-04")
    description = models.TextField()
    cover_image = models.ImageField(upload_to="events/", blank=True, null=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["start_date"]
        verbose_name = "Event"
        verbose_name_plural = "Events"

    def __str__(self):
        return self.title


class GalleryAlbum(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=160, unique=True)
    description = models.TextField(blank=True)
    cover_image = models.ImageField(upload_to="gallery/covers/", blank=True, null=True)
    video_url = models.URLField(blank=True, help_text="Optional YouTube/Vimeo embed URL")
    is_published = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Gallery Album"
        verbose_name_plural = "Gallery Albums"

    def __str__(self):
        return self.title


class GalleryImage(models.Model):
    album = models.ForeignKey(GalleryAlbum, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="gallery/photos/")
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Gallery Image"
        verbose_name_plural = "Gallery Images"

    def __str__(self):
        return self.caption or f"Image #{self.pk} in {self.album.title}"


class DownloadDocument(models.Model):
    CATEGORY_CHOICES = [
        ("prospectus", "Prospectus & Forms"),
        ("calendar", "Academic Calendar"),
        ("syllabus", "Syllabus"),
        ("notice", "Official Circular"),
        ("other", "Other"),
    ]
    title = models.CharField(max_length=180)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES, default="other", db_index=True)
    file = models.FileField(upload_to="downloads/")
    description = models.TextField(blank=True)
    is_published = models.BooleanField(default=True, db_index=True)
    uploaded_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "Downloadable Document"
        verbose_name_plural = "Downloads & Documents"

    def __str__(self):
        return self.title
