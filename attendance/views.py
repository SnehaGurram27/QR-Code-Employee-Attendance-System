from django.contrib import messages
from django.core import signing
from django.core.mail import send_mail
from django.urls import reverse
from django.conf import settings
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .decorators import admin_required, employee_required
from .forms import EmployeeRegisterForm, ForgotPasswordForm, ResetPasswordForm
from django.utils import timezone
import io

import qrcode
from django.http import HttpResponse, JsonResponse
from PIL import Image, ImageDraw, ImageFont

from .models import Attendance, Employee


def home(request):
    return render(request, "attendance/index.html", {"nav": "home"})


def logout_view(request):
    request.session.flush()  # clears the login session
    return redirect("home")


def employee_register(request):
    if request.method == "POST":
        form = EmployeeRegisterForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration Successful", extra_tags="popup")
            return redirect("employee_login")
    else:
        form = EmployeeRegisterForm()
    return render(request, "attendance/employee_register.html", {"form": form})


def employee_login(request):
    error = None
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        password = request.POST.get("password", "").strip()
        # names are not unique, so check every employee with that name
        for employee in Employee.objects.filter(name=name):
            if employee.check_password(password):
                if not employee.is_active_employee:
                    error = "Your account is not activated yet."
                    break
                request.session.flush()
                request.session["emp_id"] = employee.emp_id
                request.session["emp_name"] = employee.name
                return redirect("employee_home")
        else:
            error = "Invalid Name or Password"
    return render(request, "attendance/employee_login.html", {"error": error})


@employee_required
def employee_home(request):
    return render(request, "attendance/employee_home.html", {"enav": "home"})



RESET_SALT = "employee-password-reset"
RESET_MAX_AGE = 60 * 30  # link valid for 30 minutes


def _make_token(employee):
    # part of the password hash is inside the token, so the link stops
    # working as soon as the password changes (one-time use)
    return signing.dumps({"id": employee.emp_id, "p": employee.password[-10:]}, salt=RESET_SALT)


def _employee_from_token(token):
    try:
        data = signing.loads(token, salt=RESET_SALT, max_age=RESET_MAX_AGE)
        employee = Employee.objects.get(pk=data["id"])
    except (signing.BadSignature, Employee.DoesNotExist, KeyError):
        return None
    if employee.password[-10:] != data["p"]:
        return None
    return employee


def forgot_password(request):
    if request.method == "POST":
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            for employee in Employee.objects.filter(email__iexact=email, status=Employee.ACTIVE):
                link = request.build_absolute_uri(
                    reverse("reset_password", args=[_make_token(employee)])
                )
                send_mail(
                    "Reset your QR Attendance password",
                    f"Hello {employee.name},\n\nClick this link to set a new password "
                    f"(valid for 30 minutes):\n{link}\n\n"
                    "If you did not ask for this, ignore this email.",
                    None,
                    [employee.email],
                )
            messages.success(
                request,
                "If this email is registered, a password reset link has been sent.",
                extra_tags="popup",
            )
            return redirect("employee_login")
    else:
        form = ForgotPasswordForm()
    return render(request, "attendance/forgot_password.html", {"form": form})


def reset_password(request, token):
    employee = _employee_from_token(token)
    if employee is None:
        messages.error(request, "This reset link is invalid or has expired.", extra_tags="popup")
        return redirect("forgot_password")
    if request.method == "POST":
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            employee.set_password(form.cleaned_data["password"])
            employee.save(update_fields=["password"])
            messages.success(
                request, "Password changed successfully. Please log in.", extra_tags="popup"
            )
            return redirect("employee_login")
    else:
        form = ResetPasswordForm()
    return render(request, "attendance/reset_password.html", {"form": form})

def admin_login(request):
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        if username == settings.ADMIN_USERNAME and password == settings.ADMIN_PASSWORD:
            request.session.flush()
            request.session["admin"] = username
            return redirect("admin_home")
        error = "Invalid Login"
    return render(request, "attendance/admin_login.html", {"nav": "admin", "error": error})


@admin_required
def admin_home(request):
    return render(request, "attendance/admin_home.html", {"anav": "home"})



@admin_required
def employee_details(request):
    employees = Employee.objects.all()
    return render(
        request,
        "attendance/employee_details.html",
        {"anav": "details", "employees": employees},
    )


@admin_required
def employee_activation(request):
    employees = Employee.objects.all()
    return render(
        request,
        "attendance/employee_activation.html",
        {"anav": "activation", "employees": employees},
    )


@admin_required
@require_POST
def employee_set_status(request, emp_id, action):
    employee = get_object_or_404(Employee, pk=emp_id)
    if action == "activate":
        employee.status = Employee.ACTIVE
        employee.save(update_fields=["status"])
        messages.success(request, f"{employee.name} activated successfully", extra_tags="popup")
    elif action == "deactivate":
        employee.status = Employee.INACTIVE
        employee.save(update_fields=["status"])
        messages.success(request, f"{employee.name} deactivated successfully", extra_tags="popup")
    elif action == "delete":
        employee.delete()
        messages.success(request, f"{employee.name} deleted successfully", extra_tags="popup")
    return redirect("employee_activation")


def scan_attendance(request):
    return render(request, "attendance/attendance.html", {"nav": "attendance"})


@require_POST
def mark_attendance(request):
    data = request.POST.get("empData", "").strip()
    if not data.isdigit():
        return JsonResponse({"ok": False, "message": "Invalid QR code"}, status=400)

    try:
        employee = Employee.objects.get(emp_id=int(data))
    except Employee.DoesNotExist:
        return JsonResponse({"ok": False, "message": "Employee not found"}, status=404)

    if not employee.is_active_employee:
        return JsonResponse(
            {"ok": False, "message": f"{employee.name}, your account is not active"},
            status=403,
        )

    now = timezone.localtime()
    record, created = Attendance.objects.get_or_create(
        employee=employee,
        present_date=now.date(),
        defaults={
            "attendance_time": now.time().replace(microsecond=0),
            "name": employee.name,
            "department": employee.department,
            "designation": employee.designation,
        },
    )
    if created:
        msg = f"{employee.name}, your attendance has been registered"
    else:
        msg = f"{employee.name}, your attendance was already registered today"
    return JsonResponse({"ok": True, "created": created, "message": msg})


@admin_required
def attendance_logs(request):
    logs = Attendance.objects.select_related("employee")
    return render(request, "attendance/attendance_logs.html", {"anav": "logs", "logs": logs})


@admin_required
def check_attendance(request):
    today = timezone.localdate()
    present_ids = set(
        Attendance.objects.filter(present_date=today).values_list("employee_id", flat=True)
    )
    employees = Employee.objects.filter(status=Employee.ACTIVE)
    rows = [(e, e.emp_id in present_ids) for e in employees]
    return render(
        request,
        "attendance/check_attendance.html",
        {"anav": "check", "rows": rows, "today": today,
         "present_count": len(present_ids), "total": len(rows)},
    )


@employee_required
def employee_attendance_logs(request):
    logs = Attendance.objects.filter(employee_id=request.session["emp_id"])
    return render(
        request, "attendance/employee_attendance_logs.html", {"enav": "logs", "logs": logs}
    )


def _qr_image(data, size):
    qr = qrcode.QRCode(box_size=10, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    return img.resize((size, size))


@employee_required
def employee_id_card(request):
    employee = get_object_or_404(Employee, pk=request.session["emp_id"])

    W, H = 640, 400
    card = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, W, 70], fill="#1da1f2")

    title_font = ImageFont.load_default(size=30)
    big = ImageFont.load_default(size=26)
    small = ImageFont.load_default(size=19)
    d.text((24, 17), "QR ATTENDANCE - EMPLOYEE ID", fill="white", font=title_font)

    # photo
    try:
        photo = Image.open(employee.photo.path).convert("RGB").resize((150, 180))
        card.paste(photo, (24, 100))
    except Exception:
        d.rectangle([24, 100, 174, 280], outline="#cfd8dc")

    # details
    x = 200
    d.text((x, 100), employee.name, fill="#222222", font=big)
    d.text((x, 142), f"ID: {employee.emp_id}", fill="#444444", font=small)
    d.text((x, 172), f"Dept: {employee.department or '-'}", fill="#444444", font=small)
    d.text((x, 202), f"Designation: {employee.designation or '-'}", fill="#444444", font=small)
    d.text((x, 232), f"Phone: {employee.phone}", fill="#444444", font=small)

    # QR code: it holds only the employee id
    card.paste(_qr_image(str(employee.emp_id), 160), (W - 160 - 24, H - 160 - 24))
    d.text((24, H - 40), "Scan the QR at the attendance kiosk", fill="#777777", font=small)

    buf = io.BytesIO()
    card.save(buf, format="PNG")
    response = HttpResponse(buf.getvalue(), content_type="image/png")
    response["Content-Disposition"] = f'attachment; filename="id_card_{employee.emp_id}.png"'
    return response
