from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .middleware import get_current_ip, get_current_user
from .models import AuditLog


AUDITED_MODELS = {
    "SchoolSettings",
    "SEOMetadata",
    "AcademicProgram",
    "FacultyMember",
    "Facility",
    "Achievement",
    "Testimonial",
    "AdmissionEnquiry",
    "Notice",
    "Event",
    "GalleryAlbum",
    "DownloadDocument",
    "NotificationCampaign",
    "LegalPage",
    "CareerOpening",
}


@receiver(post_save)
def log_model_save(sender, instance, created, **kwargs):
    model_name = sender.__name__
    if model_name not in AUDITED_MODELS:
        return
    user = get_current_user()
    if user and not user.is_authenticated:
        user = None
    AuditLog.objects.create(
        user=user,
        action="CREATE" if created else "UPDATE",
        model_name=model_name,
        object_id=str(getattr(instance, "pk", "")),
        object_repr=str(instance)[:255],
        ip_address=get_current_ip(),
    )


@receiver(post_delete)
def log_model_delete(sender, instance, **kwargs):
    model_name = sender.__name__
    if model_name not in AUDITED_MODELS:
        return
    user = get_current_user()
    if user and not user.is_authenticated:
        user = None
    AuditLog.objects.create(
        user=user,
        action="DELETE",
        model_name=model_name,
        object_id=str(getattr(instance, "pk", "")),
        object_repr=str(instance)[:255],
        ip_address=get_current_ip(),
    )
