from django.contrib import messages
from django.db.models import Prefetch
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django_ratelimit.decorators import ratelimit

from academics.models import (
    AcademicProgram,
    Achievement,
    ExamResultNotice,
    ExamRoutine,
    Examination,
    StudentGradeSheet,
    Facility,
    FacultyMember,
    Testimonial,
)
from news_events.models import DownloadDocument, GalleryAlbum, GalleryImage, Notice
from .forms import AdmissionEnquiryForm, CareerApplicationForm, ContactForm
from .models import (
    CareerOpening,
    CommunityDistribution,
    CommunityMetric,
    ExtracurricularActivity,
    FacilityGroup,
    FacilityListItem,
    FAQItem,
    LegalPage,
    SEOMetadata,
    StatisticItem,
    WhyChooseItem,
)


def _seo(slug: str, default_title: str, default_desc: str):
    seo = SEOMetadata.objects.filter(page_slug=slug).first()
    return {
        "meta_title": seo.meta_title if seo else f"{default_title} | Rosy Exclusive Secondary School",
        "meta_description": seo.meta_description if seo else default_desc,
        "seo_obj": seo,
    }


def home(request):
    ctx = {
        **_seo(
            "home",
            "Home",
            "Rosy Exclusive Secondary School in Krishnapur-04, Kanchanpur, Nepal. Established 2054 B.S.",
        ),
        "programs": AcademicProgram.objects.filter(is_published=True)[:5],
        "why_items": WhyChooseItem.objects.filter(is_published=True)[:6],
        "facilities": Facility.objects.filter(is_published=True)[:6],
        "stats": StatisticItem.objects.filter(is_published=True)[:4],
        "community_metrics": CommunityMetric.objects.filter(is_published=True),
        "community_distributions": [
            distribution.as_template_context()
            for distribution in CommunityDistribution.objects.filter(is_published=True)
        ],
        "achievements": Achievement.objects.filter(is_published=True)[:4],
        "notices": Notice.objects.filter(is_published=True)[:4],
        "albums": GalleryAlbum.objects.filter(is_published=True).prefetch_related("images")[:4],
        "testimonials": Testimonial.objects.filter(is_approved=True, is_published=True)[:4],
    }
    return render(request, "pages/home.html", ctx)


def about(request):
    ctx = {
        **_seo("about", "About Us", "Learn about Rosy Exclusive Secondary School, established in 2054 B.S. in Krishnapur-04, Kanchanpur."),
        "why_items": WhyChooseItem.objects.filter(is_published=True),
        "stats": StatisticItem.objects.filter(is_published=True),
        "leadership": FacultyMember.objects.filter(is_published=True)[:6],
        "facilities": Facility.objects.filter(is_published=True)[:6],
    }
    return render(request, "pages/about.html", ctx)


def academics(request):
    ctx = {
        **_seo("academics", "Academics", "Academic programs and curriculum at Rosy Exclusive Secondary School."),
        "programs": AcademicProgram.objects.filter(is_published=True),
        "routines": ExamRoutine.objects.filter(is_published=True)[:3],
        "faqs": FAQItem.objects.filter(is_published=True, category__icontains="Academic")[:5],
    }
    return render(request, "pages/academics.html", ctx)


def program_detail(request, slug):
    program = get_object_or_404(AcademicProgram, slug=slug, is_published=True)
    ctx = {
        "meta_title": f"{program.name} | Rosy Exclusive Secondary School",
        "meta_description": program.summary,
        "program": program,
        "other_programs": AcademicProgram.objects.filter(is_published=True).exclude(pk=program.pk)[:3],
    }
    return render(request, "pages/program_detail.html", ctx)


def exam_routines(request):
    q = request.GET.get("q", "").strip()
    level = request.GET.get("level", "").strip()
    qs = ExamRoutine.objects.filter(is_published=True)
    if q:
        qs = qs.filter(title__icontains=q)
    if level:
        qs = qs.filter(academic_level__iexact=level)
    ctx = {
        **_seo("exam-routines", "Exam Routines", "Official examination routines and schedules."),
        "routines": qs,
        "q": q,
        "level": level,
    }
    return render(request, "pages/exam_routines.html", ctx)


def exam_results(request):
    q = request.GET.get("q", "").strip()
    level = request.GET.get("level", "").strip()
    exam_id = request.GET.get("exam", "").strip()
    roll_number = request.GET.get("roll_number", "").strip()
    date_of_birth = request.GET.get("date_of_birth", "").strip()

    examinations = Examination.objects.filter(is_published=True)
    grade_sheet = None
    lookup_error = ""
    if roll_number or date_of_birth:
        if not roll_number or not date_of_birth:
            lookup_error = "Please enter both your Roll Number and Date of Birth (BS)."
        else:
            qs_gs = StudentGradeSheet.objects.filter(
                roll_number__iexact=roll_number,
                is_published=True,
            ).filter(models.Q(dob_bs=date_of_birth) | models.Q(date_of_birth=date_of_birth))
            if exam_id.isdigit():
                qs_gs = qs_gs.filter(examination_id=int(exam_id))
            grade_sheet = qs_gs.prefetch_related("subjects").first()
            if not grade_sheet:
                lookup_error = "No published grade sheet found for that Roll Number and Date of Birth."

    qs = ExamResultNotice.objects.filter(is_published=True)
    if q:
        qs = qs.filter(title__icontains=q)
    if level:
        qs = qs.filter(academic_level__iexact=level)
    ctx = {
        **_seo("exam-results", "Exam Results", "Official examination result notices and publications."),
        "results": qs,
        "examinations": examinations,
        "exam_id": exam_id,
        "q": q,
        "level": level,
        "roll_number": roll_number,
        "date_of_birth": date_of_birth,
        "grade_sheet": grade_sheet,
        "lookup_error": lookup_error,
    }
    return render(request, "pages/exam_results.html", ctx)


def faculty(request):
    ctx = {
        **_seo("faculty", "Faculty & Staff", "Meet the dedicated educators and staff at Rosy Exclusive Secondary School."),
        "faculty_list": FacultyMember.objects.filter(is_published=True),
    }
    return render(request, "pages/faculty.html", ctx)


def facilities(request):
    facility_groups = FacilityGroup.objects.filter(is_published=True).prefetch_related(
        Prefetch(
            "items",
            queryset=FacilityListItem.objects.filter(is_published=True),
            to_attr="published_items",
        )
    )
    ctx = {
        **_seo("facilities", "Facilities", "Campus facilities and learning spaces at Rosy Exclusive Secondary School."),
        "facility_groups": facility_groups,
        "activities": ExtracurricularActivity.objects.filter(is_published=True),
    }
    return render(request, "pages/facilities.html", ctx)


@ratelimit(key="ip", rate="10/m", method="POST", block=True)
def admissions(request):
    if request.method == "POST":
        form = AdmissionEnquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Thank you! Your admission enquiry has been received. Our school office will contact you shortly.",
            )
            return redirect("admissions")
    else:
        form = AdmissionEnquiryForm()

    ctx = {
        **_seo("admissions", "Admissions", "Apply or submit an admission enquiry for Rosy Exclusive Secondary School."),
        "form": form,
        "programs": AcademicProgram.objects.filter(is_published=True),
    }
    return render(request, "pages/admissions.html", ctx)


def events(request):
    return redirect("notices")


def gallery(request):
    if request.method == "POST" and request.FILES.get("image"):
        category = request.POST.get("category", "students").strip().lower()
        caption = request.POST.get("caption", "").strip()
        album_title = "Teachers" if category == "teachers" else "Students"
        album_slug = "teachers" if category == "teachers" else "students"
        album, _ = GalleryAlbum.objects.get_or_create(
            slug=album_slug,
            defaults={"title": album_title, "is_published": True},
        )
        GalleryImage.objects.create(
            album=album,
            image=request.FILES["image"],
            caption=caption or album_title,
        )
        messages.success(request, f"Photo uploaded to {album_title} gallery.")
        return redirect("gallery")

    ctx = {
        **_seo("gallery", "Photo & Video Gallery", "Campus life and event albums from Rosy Exclusive Secondary School."),
        "albums": GalleryAlbum.objects.filter(is_published=True).prefetch_related("images"),
        "student_uploads": GalleryImage.objects.filter(album__slug="students"),
        "teacher_uploads": GalleryImage.objects.filter(album__slug="teachers"),
        "teachers": FacultyMember.objects.filter(is_published=True),
    }
    return render(request, "pages/gallery.html", ctx)


def notices(request):
    category = request.GET.get("category", "").strip()
    qs = Notice.objects.filter(is_published=True)
    if category:
        qs = qs.filter(category=category)
    ctx = {
        **_seo("notices", "News & Notices", "Official announcements, exam schedules, and circulars from Rosy Exclusive Secondary School."),
        "notices_list": qs,
        "selected_category": category,
    }
    return render(request, "pages/notices.html", ctx)


def notice_detail(request, slug):
    notice = get_object_or_404(Notice, slug=slug, is_published=True)
    ctx = {
        "meta_title": f"{notice.title} | Rosy Exclusive Secondary School",
        "meta_description": notice.summary,
        "notice": notice,
    }
    return render(request, "pages/notice_detail.html", ctx)


def achievements(request):
    ctx = {
        **_seo("achievements", "Achievements", "Verified student and school achievements at Rosy Exclusive Secondary School."),
        "achievements_list": Achievement.objects.filter(is_published=True),
    }
    return render(request, "pages/achievements.html", ctx)


def downloads(request):
    ctx = {
        **_seo("downloads", "Downloads", "Downloadable prospectuses, calendars, and official forms."),
        "documents": DownloadDocument.objects.filter(is_published=True),
    }
    return render(request, "pages/downloads.html", ctx)


def faq(request):
    ctx = {
        **_seo("faq", "Frequently Asked Questions", "Answers to common questions about admissions, timings, and academics."),
        "faqs": FAQItem.objects.filter(is_published=True),
    }
    return render(request, "pages/faq.html", ctx)


@ratelimit(key="ip", rate="10/m", method="POST", block=True)
def careers(request):
    if request.method == "POST":
        form = CareerApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! Your job application and CV have been submitted.")
            return redirect("careers")
    else:
        form = CareerApplicationForm()
    ctx = {
        **_seo("careers", "Careers", "Teaching and staff career opportunities at Rosy Exclusive Secondary School."),
        "openings": CareerOpening.objects.filter(is_published=True),
        "form": form,
    }
    return render(request, "pages/careers.html", ctx)


@ratelimit(key="ip", rate="10/m", method="POST", block=True)
def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you for contacting us. We will respond during school office hours.")
            return redirect("contact")
    else:
        form = ContactForm()

    ctx = {
        **_seo("contact", "Contact Us", "Contact Rosy Exclusive Secondary School in Krishnapur-04, Kanchanpur, Nepal. Phone: 099-417025."),
        "form": form,
    }
    return render(request, "pages/contact.html", ctx)


def legal_page(request, slug):
    page = LegalPage.objects.filter(slug=slug).first()
    title = page.title if page else ("Privacy Policy" if slug == "privacy" else "Terms & Conditions")
    ctx = {
        "meta_title": f"{title} | Rosy Exclusive Secondary School",
        "meta_description": f"{title} for Rosy Exclusive Secondary School.",
        "legal_page": page,
        "fallback_title": title,
        "slug": slug,
    }
    return render(request, "pages/legal.html", ctx)


def offline(request):
    return render(request, "pages/offline.html", {"meta_title": "Offline | Rosy Exclusive Secondary School"})


def manifest_json(request):
    data = {
        "name": "Rosy Exclusive Secondary School",
        "short_name": "Rosy School",
        "description": "Official PWA of Rosy Exclusive Secondary School, Krishnapur-04, Kanchanpur, Nepal.",
        "id": "/",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "display_override": ["standalone", "minimal-ui"],
        "orientation": "any",
        "background_color": "#FEF6DC",
        "theme_color": "#1B3278",
        "categories": ["education"],
        "icons": [
            {"src": static("icons/icon-192x192.png"), "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": static("icons/icon-512x512.png"), "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    return JsonResponse(data, content_type="application/manifest+json")


def service_worker(request):
    return render(request, "pwa/sw.js", content_type="application/javascript")


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        f"Sitemap: {request.scheme}://{request.get_host()}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")
