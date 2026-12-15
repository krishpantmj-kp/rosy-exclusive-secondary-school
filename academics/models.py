from django.db import models


class AcademicProgram(models.Model):
    LEVEL_CHOICES = [
        ("pre_primary", "Pre-Primary"),
        ("primary", "Primary (Grades 1–5)"),
        ("lower_secondary", "Basic / Lower Secondary (Grades 6–8)"),
        ("secondary", "Secondary (Grades 9–10 / SEE)"),
        ("higher_secondary", "Higher Secondary (+2 / Grades 11–12)"),
    ]
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=160, unique=True)
    level = models.CharField(max_length=30, choices=LEVEL_CHOICES, db_index=True)
    summary = models.CharField(max_length=255)
    description = models.TextField()
    curriculum_highlights = models.TextField(blank=True)
    eligibility = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Academic Program"
        verbose_name_plural = "Academic Programs"

    def __str__(self):
        return self.name


class FacultyMember(models.Model):
    name = models.CharField(max_length=120)
    designation = models.CharField(max_length=120)
    department = models.CharField(max_length=100, db_index=True)
    qualification = models.CharField(max_length=160, blank=True)
    bio = models.TextField(blank=True)
    photo = models.ImageField(upload_to="faculty/", blank=True, null=True)
    email = models.EmailField(blank=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Faculty & Staff"
        verbose_name_plural = "Faculty & Staff"

    def __str__(self):
        return f"{self.name} ({self.designation})"


class Facility(models.Model):
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=140, unique=True)
    category = models.CharField(max_length=80, default="Campus", db_index=True)
    description = models.TextField()
    image = models.ImageField(upload_to="facilities/", blank=True, null=True)
    order = models.PositiveIntegerField(default=0, db_index=True)
    is_published = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Facility"
        verbose_name_plural = "Facilities"

    def __str__(self):
        return self.name


class Achievement(models.Model):
    title = models.CharField(max_length=180)
    year = models.CharField(max_length=20, db_index=True)
    category = models.CharField(max_length=80, default="Academic", db_index=True)
    description = models.TextField()
    image = models.ImageField(upload_to="achievements/", blank=True, null=True)
    is_published = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-year", "-created_at"]
        verbose_name = "Achievement"
        verbose_name_plural = "Achievements"

    def __str__(self):
        return f"{self.title} ({self.year})"


class Testimonial(models.Model):
    author_name = models.CharField(max_length=120)
    author_role = models.CharField(max_length=120, help_text="e.g. Parent, Alumni, Guardian")
    quote = models.TextField()
    photo = models.ImageField(upload_to="testimonials/", blank=True, null=True)
    is_approved = models.BooleanField(default=False, db_index=True)
    is_published = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Testimonial"
        verbose_name_plural = "Testimonials"

    def __str__(self):
        return f"{self.author_name} — {self.author_role}"


class AdmissionEnquiry(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("scheduled", "Visit Scheduled"),
        ("enrolled", "Enrolled"),
        ("closed", "Closed"),
    ]
    student_name = models.CharField(max_length=120)
    parent_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField(blank=True)
    grade_applying_for = models.CharField(max_length=60)
    previous_school = models.CharField(max_length=160, blank=True)
    address = models.CharField(max_length=255)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Admission Enquiry"
        verbose_name_plural = "Admission Enquiries"

    def __str__(self):
        return f"{self.student_name} — {self.grade_applying_for}"


class ExamRoutine(models.Model):
    title = models.CharField(max_length=180)
    academic_level = models.CharField(max_length=60, db_index=True, help_text="e.g. Secondary, Primary, +2")
    grade_class = models.CharField(max_length=60, db_index=True, help_text="e.g. Grade 10, All Classes")
    exam_year = models.CharField(max_length=20, db_index=True, help_text="e.g. 2083 B.S.")
    file = models.FileField(upload_to="exam_routines/")
    is_published = models.BooleanField(default=True, db_index=True)
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at"]
        verbose_name = "Exam Routine"
        verbose_name_plural = "Exam Routines"

    def __str__(self):
        return f"{self.title} ({self.exam_year})"


class ExamResultNotice(models.Model):
    title = models.CharField(max_length=180)
    academic_level = models.CharField(max_length=60, db_index=True)
    grade_class = models.CharField(max_length=60, db_index=True)
    exam_year = models.CharField(max_length=20, db_index=True)
    summary = models.TextField(blank=True)
    file = models.FileField(upload_to="exam_results/", blank=True, null=True)
    is_published = models.BooleanField(default=True, db_index=True)
    published_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-published_at"]
        verbose_name = "Exam Result Notice"
        verbose_name_plural = "Exam Result Notices"

    def __str__(self):
        return f"{self.title} ({self.exam_year})"
