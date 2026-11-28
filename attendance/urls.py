from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("logout/", views.logout_view, name="logout"),
    path("employee-register/", views.employee_register, name="employee_register"),
    path("employee-login/", views.employee_login, name="employee_login"),
    path("employee-home/", views.employee_home, name="employee_home"),
    path("forgot-password/", views.forgot_password, name="forgot_password"),
    path("reset-password/<str:token>/", views.reset_password, name="reset_password"),
    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin-home/", views.admin_home, name="admin_home"),
    path("employee-details/", views.employee_details, name="employee_details"),
    path("employee-activation/", views.employee_activation, name="employee_activation"),
    path(
        "employee-activation/<int:emp_id>/<str:action>/",
        views.employee_set_status,
        name="employee_set_status",
    ),
    path("attendance/", views.scan_attendance, name="scan_attendance"),
    path("mark-attendance/", views.mark_attendance, name="mark_attendance"),
    path("attendance-logs/", views.attendance_logs, name="attendance_logs"),
    path("check-attendance/", views.check_attendance, name="check_attendance"),
    path("employee-attendance-logs/", views.employee_attendance_logs, name="employee_attendance_logs"),
    path("employee-id-card/", views.employee_id_card, name="employee_id_card"),
]