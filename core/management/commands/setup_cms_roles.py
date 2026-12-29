from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand


ROLE_MODELS = {
    "Super Admin": "__all__",
    "Content Manager": [
        ("core", "schoolsettings"),
        ("core", "seometadata"),
        ("core", "whychooseitem"),
        ("core", "statisticitem"),
        ("core", "communitymetric"),
        ("core", "communitydistribution"),
        ("core", "facilitygroup"),
        ("core", "facilitylistitem"),
        ("core", "extracurricularactivity"),
        ("core", "faqitem"),
        ("core", "legalpage"),
        ("academics", "academicprogram"),
        ("academics", "facultymember"),
        ("academics", "facility"),
        ("academics", "achievement"),
        ("academics", "testimonial"),
        ("news_events", "event"),
        ("news_events", "galleryalbum"),
        ("news_events", "galleryimage"),
        ("news_events", "downloaddocument"),
    ],
    "Academic Manager": [
        ("academics", "academicprogram"),
        ("academics", "facultymember"),
        ("academics", "examroutine"),
        ("academics", "examresultnotice"),
        ("academics", "examination"),
        ("academics", "studentgradesheet"),
        ("academics", "subjectgrade"),
        ("news_events", "event"),
    ],
    "Notice Manager": [
        ("news_events", "notice"),
        ("news_events", "event"),
        ("notifications", "notificationcampaign"),
        ("notifications", "pushsubscription"),
        ("notifications", "notificationdeliverylog"),
    ],
    "Admission Manager": [
        ("academics", "admissionenquiry"),
        ("core", "contactmessage"),
        ("core", "careeropening"),
        ("core", "careerapplication"),
    ],
}


class Command(BaseCommand):
    help = "Create or update Rosy Exclusive CMS staff roles and Django permissions."

    def handle(self, *args, **options):
        for role_name, model_specs in ROLE_MODELS.items():
            group, created = Group.objects.get_or_create(name=role_name)
            if model_specs == "__all__":
                perms = Permission.objects.all()
            else:
                cts = []
                for app_label, model_name in model_specs:
                    ct = ContentType.objects.filter(app_label=app_label, model=model_name).first()
                    if ct:
                        cts.append(ct)
                perms = Permission.objects.filter(content_type__in=cts)
            group.permissions.set(perms)
            status = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(f"{status} role '{role_name}' ({perms.count()} permissions)"))
