from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class Employee(models.Model):
    ACTIVE = "Active"
    INACTIVE = "Inactive"
    STATUS_CHOICES = [(ACTIVE, "Active"), (INACTIVE, "Inactive")]

    emp_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=255, blank=True)
    department = models.CharField(max_length=100, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    dob = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="employee_photos/")
    password = models.CharField(max_length=128)  # stored hashed
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["emp_id"]

    def __str__(self):
        return f"{self.emp_id} - {self.name}"

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    @property
    def is_active_employee(self):
        return self.status == self.ACTIVE


class Attendance(models.Model):
    employee = models.ForeignKey(
        Employee, on_delete=models.CASCADE, related_name="attendance_records"
    )
    present_date = models.DateField()
    attendance_time = models.TimeField()
    name = models.CharField(max_length=100)
    department = models.CharField(max_length=100, blank=True)
    designation = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["employee", "present_date"], name="one_attendance_per_day"
            )
        ]

    def __str__(self):
        return f"{self.name} - {self.present_date}"