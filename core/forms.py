import nh3
from django import forms
from academics.models import AdmissionEnquiry
from .models import CareerApplication, ContactMessage


class AdmissionEnquiryForm(forms.ModelForm):
    class Meta:
        model = AdmissionEnquiry
        fields = [
            "student_name",
            "parent_name",
            "phone",
            "email",
            "grade_applying_for",
            "previous_school",
            "address",
            "message",
        ]
        widgets = {
            "student_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Student's Full Name"}),
            "parent_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Parent / Guardian Name"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "e.g. 98XXXXXXXX"}),
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "Optional email address"}),
            "grade_applying_for": forms.TextInput(attrs={"class": "form-input", "placeholder": "e.g. Grade 5, Grade 9, +2"}),
            "previous_school": forms.TextInput(attrs={"class": "form-input", "placeholder": "Previous School (if applicable)"}),
            "address": forms.TextInput(attrs={"class": "form-input", "placeholder": "Municipality / Ward / Tole"}),
            "message": forms.Textarea(attrs={"class": "form-input", "rows": 4, "placeholder": "Any questions or notes..."}),
        }

    def clean_message(self):
        return nh3.clean(self.cleaned_data.get("message", ""))


class CareerApplicationForm(forms.ModelForm):
    class Meta:
        model = CareerApplication
        fields = ["opening", "applicant_name", "phone", "email", "cv_file", "cover_letter"]
        widgets = {
            "opening": forms.Select(attrs={"class": "form-input"}),
            "applicant_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Your Full Name"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "Phone Number"}),
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "Email Address"}),
            "cv_file": forms.ClearableFileInput(attrs={"class": "form-input", "accept": ".pdf,.doc,.docx"}),
            "cover_letter": forms.Textarea(attrs={"class": "form-input", "rows": 4, "placeholder": "Brief cover letter..."}),
        }

    def clean_cv_file(self):
        f = self.cleaned_data.get("cv_file")
        if f:
            if f.size > 5 * 1024 * 1024:
                raise forms.ValidationError("CV file must be under 5 MB.")
            ext = f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
            if ext not in ("pdf", "doc", "docx"):
                raise forms.ValidationError("Only PDF, DOC, or DOCX files are allowed.")
        return f

    def clean_cover_letter(self):
        return nh3.clean(self.cleaned_data.get("cover_letter", ""))


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "phone", "email", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Your Full Name"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "Phone Number"}),
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "Optional Email"}),
            "subject": forms.TextInput(attrs={"class": "form-input", "placeholder": "Subject"}),
            "message": forms.Textarea(attrs={"class": "form-input", "rows": 4, "placeholder": "How can we help you?"}),
        }

    def clean_message(self):
        return nh3.clean(self.cleaned_data.get("message", ""))


class CareerApplicationForm(forms.ModelForm):
    class Meta:
        model = CareerApplication
        fields = ["opening", "applicant_name", "phone", "email", "cv_file", "cover_letter"]
        widgets = {
            "opening": forms.Select(attrs={"class": "form-input"}),
            "applicant_name": forms.TextInput(attrs={"class": "form-input", "placeholder": "Your Full Name"}),
            "phone": forms.TextInput(attrs={"class": "form-input", "placeholder": "Phone Number"}),
            "email": forms.EmailInput(attrs={"class": "form-input", "placeholder": "Email Address"}),
            "cv_file": forms.ClearableFileInput(attrs={"class": "form-input", "accept": ".pdf,.doc,.docx"}),
            "cover_letter": forms.Textarea(attrs={"class": "form-input", "rows": 4, "placeholder": "Brief cover letter..."}),
        }

    def clean_cv_file(self):
        f = self.cleaned_data.get("cv_file")
        if f:
            if f.size > 5 * 1024 * 1024:
                raise forms.ValidationError("CV file must be under 5 MB.")
            ext = f.name.rsplit(".", 1)[-1].lower() if "." in f.name else ""
            if ext not in ("pdf", "doc", "docx"):
                raise forms.ValidationError("Only PDF, DOC, or DOCX files are allowed.")
        return f

    def clean_cover_letter(self):
        return nh3.clean(self.cleaned_data.get("cover_letter", ""))
