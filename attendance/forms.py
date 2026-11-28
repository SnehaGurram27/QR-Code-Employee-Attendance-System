import re

from django import forms

from .models import Employee


class EmployeeRegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Password"}))

    class Meta:
        model = Employee
        fields = [
            "name", "photo", "dob", "email", "phone",
            "address", "department", "designation", "password",
        ]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Employee Name"}),
            "dob": forms.DateInput(attrs={"type": "date"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email"}),
            "phone": forms.TextInput(attrs={
                "placeholder": "Phone Number", "maxlength": "10", "inputmode": "numeric"}),
            "address": forms.TextInput(attrs={"placeholder": "Address"}),
            "department": forms.TextInput(attrs={"placeholder": "Department"}),
            "designation": forms.TextInput(attrs={"placeholder": "Designation"}),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not re.fullmatch(r"[6-9]\d{9}", phone):
            raise forms.ValidationError("Please enter a valid 10-digit phone number.")
        return phone

    def clean_password(self):
        p = self.cleaned_data["password"]
        if not re.fullmatch(r"(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}", p):
            raise forms.ValidationError(
                "Password must be at least 8 characters and include an uppercase letter, "
                "a lowercase letter, a number and a special character."
            )
        return p

    def save(self, commit=True):
        employee = super().save(commit=False)
        employee.set_password(self.cleaned_data["password"])  # store hashed
        if commit:
            employee.save()
        return employee



STRONG_PASSWORD_RE = r"(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}"


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"placeholder": "Registered Email"}))


class ResetPasswordForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "New Password"}))
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Confirm Password"})
    )

    def clean_password(self):
        p = self.cleaned_data["password"]
        if not re.fullmatch(STRONG_PASSWORD_RE, p):
            raise forms.ValidationError(
                "Password must be at least 8 characters and include an uppercase letter, "
                "a lowercase letter, a number and a special character."
            )
        return p

    def clean(self):
        cleaned = super().clean()
        p, c = cleaned.get("password"), cleaned.get("confirm_password")
        if p and c and p != c:
            self.add_error("confirm_password", "Passwords do not match.")
        return cleaned

