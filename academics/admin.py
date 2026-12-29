import csv
import io
import re
from decimal import Decimal, InvalidOperation

from django.contrib import admin, messages
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import path, reverse
from django.utils.html import format_html
from openpyxl import Workbook, load_workbook
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    AcademicProgram,
    Achievement,
    AdmissionEnquiry,
    Examination,
    ExamResultNotice,
    ExamRoutine,
    Facility,
    FacultyMember,
    StudentGradeSheet,
    SubjectGrade,
    Testimonial,
)


@admin.register(AcademicProgram)
class AcademicProgramAdmin(ModelAdmin):
    list_display = ("name", "level", "order", "is_published")
    list_filter = ("level", "is_published")
    list_editable = ("order", "is_published")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(FacultyMember)
class FacultyMemberAdmin(ModelAdmin):
    list_display = ("photo_thumb", "name", "designation", "department", "order", "is_published")
    list_filter = ("department", "is_published")
    list_editable = ("order", "is_published")
    search_fields = ("name", "designation", "department")
    list_per_page = 25

    @admin.display(description="Photo")
    def photo_thumb(self, obj):
        if obj.photo:
            return format_html('<img src="{}" style="width:36px;height:36px;border-radius:50%;object-fit:cover;" />', obj.photo.url)
        return "—"


@admin.register(Facility)
class FacilityAdmin(ModelAdmin):
    list_display = ("name", "category", "order", "is_published")
    list_filter = ("category", "is_published")
    list_editable = ("order", "is_published")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Achievement)
class AchievementAdmin(ModelAdmin):
    list_display = ("title", "year", "category", "is_published")
    list_filter = ("year", "category", "is_published")
    list_editable = ("is_published",)


@admin.register(Testimonial)
class TestimonialAdmin(ModelAdmin):
    list_display = ("author_name", "author_role", "is_approved", "is_published", "created_at")
    list_filter = ("is_approved", "is_published")
    list_editable = ("is_approved", "is_published")


@admin.register(AdmissionEnquiry)
class AdmissionEnquiryAdmin(ModelAdmin):
    list_display = ("student_name", "parent_name", "phone", "grade_applying_for", "status", "created_at")
    list_filter = ("status", "grade_applying_for", "created_at")
    list_editable = ("status",)
    search_fields = ("student_name", "parent_name", "phone")
    readonly_fields = ("created_at",)
    list_per_page = 25
    actions = ["export_enquiries_csv"]

    @admin.action(description="Export selected enquiries to CSV")
    def export_enquiries_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="admission_enquiries.csv"'
        writer = csv.writer(response)
        writer.writerow(["Student Name", "Parent Name", "Phone", "Grade Applying For", "Status", "Submitted At"])
        for obj in queryset:
            writer.writerow([obj.student_name, obj.parent_name, obj.phone, obj.grade_applying_for, obj.status, obj.created_at])
        return response


@admin.register(ExamRoutine)
class ExamRoutineAdmin(ModelAdmin):
    list_display = ("title", "academic_level", "grade_class", "exam_year", "is_published", "published_at")
    list_filter = ("academic_level", "exam_year", "is_published")
    list_editable = ("is_published",)
    search_fields = ("title", "grade_class", "exam_year")
    list_per_page = 25


@admin.register(ExamResultNotice)
class ExamResultNoticeAdmin(ModelAdmin):
    list_display = ("title", "academic_level", "grade_class", "exam_year", "is_published", "published_at")
    list_filter = ("academic_level", "exam_year", "is_published")
    list_editable = ("is_published",)


class SubjectGradeInline(TabularInline):
    model = SubjectGrade
    extra = 5
    fields = ("subject_name", "full_marks", "pass_marks", "obtained_marks", "grade", "order")


@admin.register(StudentGradeSheet)
class StudentGradeSheetAdmin(ModelAdmin):
    list_display = (
        "student_name",
        "roll_number",
        "date_of_birth",
        "grade_class",
        "exam_term",
        "exam_year",
        "gpa",
        "result_status",
        "is_published",
    )
    list_filter = ("exam_year", "exam_term", "grade_class", "result_status", "is_published")
    search_fields = ("student_name", "roll_number", "date_of_birth")
    list_per_page = 30
    inlines = [SubjectGradeInline]
    actions = ["publish_results", "export_results_csv"]

    @admin.action(description="Publish selected student results")
    def publish_results(self, request, queryset):
        queryset.update(is_published=True)
        self.message_user(request, "Selected student results published.", messages.SUCCESS)

    @admin.action(description="Export selected results to CSV")
    def export_results_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="student_results.csv"'
        writer = csv.writer(response)
        writer.writerow(["Roll Number", "Student Name", "Class", "Exam Term", "Year", "GPA", "Status", "Published"])
        for obj in queryset:
            writer.writerow([obj.roll_number, obj.student_name, obj.grade_class, obj.exam_term, obj.exam_year, obj.gpa, obj.result_status, obj.is_published])
        return response


@admin.register(Examination)
class ExaminationAdmin(ModelAdmin):
    list_display = ("name", "grade_class", "section", "exam_type", "exam_year", "is_published", "import_link")
    list_filter = ("exam_year", "exam_type", "grade_class", "is_published")
    search_fields = ("name", "grade_class", "exam_year")
    actions = ["publish_examinations", "unpublish_examinations"]

    def import_link(self, obj):
        url = reverse("admin:academics_examination_import_excel", args=[obj.pk])
        return format_html('<a href="{}" style="color:#4f46e5;font-weight:600;">Import Excel</a>', url)

    import_link.short_description = "Bulk Excel"

    @admin.action(description="Publish selected examinations and their results")
    def publish_examinations(self, request, queryset):
        queryset.update(is_published=True)
        StudentGradeSheet.objects.filter(examination__in=queryset).update(is_published=True)
        self.message_user(request, "Selected examinations and their results are now published.", messages.SUCCESS)

    @admin.action(description="Unpublish selected examinations and their results")
    def unpublish_examinations(self, request, queryset):
        queryset.update(is_published=False)
        StudentGradeSheet.objects.filter(examination__in=queryset).update(is_published=False)
        self.message_user(request, "Selected examinations and their results have been unpublished.", messages.WARNING)

    def get_urls(self):
        custom = [
            path("download-template/", self.admin_site.admin_view(self.download_template_view), name="academics_examination_download_template"),
            path("<int:exam_id>/import-excel/", self.admin_site.admin_view(self.import_excel_view), name="academics_examination_import_excel"),
        ]
        return custom + super().get_urls()

    def download_template_view(self, request):
        wb = Workbook()
        ws = wb.active
        ws.title = "Results"
        headers = [
            "Roll Number", "Student Name", "DOB (YYYY-MM-DD BS)", "Section",
            "GPA", "Overall Grade", "Result Status", "Remarks",
            "English", "Nepali", "Mathematics", "Science", "Social Studies",
        ]
        ws.append(headers)
        ws.append(["12", "Aarav Sharma", "2068-05-14", "A", "3.65", "A+", "PASS", "Excellent", "88", "82", "95", "90", "85"])
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        resp = HttpResponse(buf.getvalue(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        resp["Content-Disposition"] = 'attachment; filename="rosy_results_template.xlsx"'
        return resp

    def import_excel_view(self, request, exam_id):
        exam = get_object_or_404(Examination, pk=exam_id)
        errors = []
        if request.method == "POST" and request.FILES.get("excel_file"):
            f = request.FILES["excel_file"]
            fname = f.name.lower()
            if not (fname.endswith(".xlsx") or fname.endswith(".csv")):
                errors.append("Invalid file format. Please upload a .xlsx Excel or .csv file.")
            else:
                try:
                    if fname.endswith(".csv"):
                        decoded = f.read().decode("utf-8-sig")
                        rows = list(csv.reader(io.StringIO(decoded)))
                    else:
                        wb = load_workbook(f, data_only=True)
                        ws = wb.active
                        rows = list(ws.iter_rows(values_only=True))
                    if len(rows) < 2:
                        errors.append("The Excel file contains no student data rows.")
                    else:
                        headers = [str(h or "").strip() for h in rows[0]]
                        subject_cols = headers[8:]
                        seen_rolls = set()
                        parsed_rows = []
                        dob_re = re.compile(r"^\d{4}-\d{2}-\d{2}$")

                        for idx, row in enumerate(rows[1:], start=2):
                            if not any(row):
                                continue
                            roll = str(row[0] or "").strip()
                            name = str(row[1] or "").strip()
                            dob_bs = str(row[2] or "").strip()
                            section = str(row[3] or exam.section or "").strip()
                            gpa_raw = row[4]
                            overall_grade = str(row[5] or "").strip()
                            status = str(row[6] or "PASS").strip().upper()
                            remarks = str(row[7] or "").strip()

                            if not roll:
                                errors.append(f"Row {idx}: Missing Roll Number.")
                            elif roll in seen_rolls:
                                errors.append(f"Row {idx}: Duplicate Roll Number '{roll}'.")
                            seen_rolls.add(roll)

                            if not name:
                                errors.append(f"Row {idx}: Missing Student Name.")
                            if not dob_re.match(dob_bs):
                                errors.append(f"Row {idx}: Invalid DOB '{dob_bs}' (expected YYYY-MM-DD BS).")
                            if status not in ("PASS", "FAIL", "WITHHELD"):
                                errors.append(f"Row {idx}: Invalid Result Status '{status}' (use PASS, FAIL, or WITHHELD).")

                            gpa_val = None
                            if gpa_raw not in (None, ""):
                                try:
                                    gpa_val = Decimal(str(gpa_raw))
                                except InvalidOperation:
                                    errors.append(f"Row {idx}: Invalid GPA '{gpa_raw}'.")

                            subj_marks = []
                            for s_idx, s_name in enumerate(subject_cols):
                                if not s_name:
                                    continue
                                val = row[8 + s_idx] if 8 + s_idx < len(row) else None
                                if val in (None, ""):
                                    continue
                                try:
                                    m = Decimal(str(val))
                                    if m < 0 or m > 100:
                                        errors.append(f"Row {idx}: Marks for {s_name} ({m}) must be between 0 and 100.")
                                    subj_marks.append((s_name, m))
                                except InvalidOperation:
                                    errors.append(f"Row {idx}: Invalid marks '{val}' for {s_name}.")

                            parsed_rows.append((roll, name, dob_bs, section, gpa_val, overall_grade, status, remarks, subj_marks))

                        if not errors:
                            publish_now = request.POST.get("publish_now") == "1"
                            with transaction.atomic():
                                if publish_now:
                                    exam.is_published = True
                                    exam.save(update_fields=["is_published"])
                                for roll, name, dob_bs, section, gpa_val, overall_grade, status, remarks, subj_marks in parsed_rows:
                                    gs, _ = StudentGradeSheet.objects.update_or_create(
                                        roll_number=roll,
                                        exam_term=exam.name,
                                        exam_year=exam.exam_year,
                                        defaults={
                                            "examination": exam,
                                            "student_name": name,
                                            "date_of_birth": dob_bs,
                                            "dob_bs": dob_bs,
                                            "grade_class": exam.grade_class,
                                            "section": section,
                                            "gpa": gpa_val,
                                            "overall_grade": overall_grade,
                                            "result_status": status,
                                            "remarks": remarks,
                                            "is_published": publish_now or exam.is_published,
                                        },
                                    )
                                    gs.subjects.all().delete()
                                    for order_i, (s_name, m) in enumerate(subj_marks, start=1):
                                        SubjectGrade.objects.create(
                                            grade_sheet=gs,
                                            subject_name=s_name,
                                            obtained_marks=m,
                                            order=order_i,
                                        )
                            messages.success(request, f"Successfully imported {len(parsed_rows)} student grade sheets.")
                            return redirect("admin:academics_examination_changelist")
                except Exception as exc:
                    errors.append(f"Could not read Excel file: {exc}")

        return render(request, "admin/academics/import_results.html", {"exam": exam, "errors": errors})
