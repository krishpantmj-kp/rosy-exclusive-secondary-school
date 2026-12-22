from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline

from .models import (
    AcademicProgram,
    Achievement,
    AdmissionEnquiry,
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
    list_display = ("name", "designation", "department", "order", "is_published")
    list_filter = ("department", "is_published")
    list_editable = ("order", "is_published")
    search_fields = ("name", "designation", "department")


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


@admin.register(ExamRoutine)
class ExamRoutineAdmin(ModelAdmin):
    list_display = ("title", "academic_level", "grade_class", "exam_year", "is_published", "published_at")
    list_filter = ("academic_level", "exam_year", "is_published")
    list_editable = ("is_published",)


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
    inlines = [SubjectGradeInline]
