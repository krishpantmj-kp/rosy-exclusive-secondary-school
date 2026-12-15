from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create least-privilege RBAC groups: Super Admin, School Administrator, Editor, Content Manager"

    def handle(self, *args, **options):
        all_perms = Permission.objects.all()

        # 1. Super Admin: full permissions
        super_admin, _ = Group.objects.get_or_create(name="Super Admin")
        super_admin.permissions.set(all_perms)

        # 2. School Administrator: all school, academics, news_events, notifications (except AuditLog delete/change)
        school_admin, _ = Group.objects.get_or_create(name="School Administrator")
        school_admin.permissions.set(
            all_perms.filter(
                content_type__app_label__in=["core", "academics", "news_events", "notifications"]
            ).exclude(codename__in=["add_auditlog", "change_auditlog", "delete_auditlog"])
        )

        # 3. Editor: manage news, events, gallery, downloads, FAQs, achievements, testimonials
        editor, _ = Group.objects.get_or_create(name="Editor")
        editor.permissions.set(
            all_perms.filter(
                content_type__app_label__in=["news_events"],
            )
            | all_perms.filter(
                content_type__model__in=["faqitem", "achievement", "testimonial"]
            )
        )

        # 4. Content Manager: view/edit academics, facilities, faculty, programs, notices (no delete)
        content_mgr, _ = Group.objects.get_or_create(name="Content Manager")
        content_mgr.permissions.set(
            all_perms.filter(
                content_type__model__in=[
                    "academicprogram",
                    "facultymember",
                    "facility",
                    "notice",
                    "event",
                    "galleryalbum",
                    "galleryimage",
                ]
            ).exclude(codename__startswith="delete_")
        )

        self.stdout.write(self.style.SUCCESS("RBAC groups configured successfully."))
