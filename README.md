# QR-Code-Employee-Attendance-System
QR Code-Based Employee Attendance Management System using Python, Django and MySQL



# QR Code-Based Employee Attendance Management System

## Project Overview
A web-based employee attendance management system
developed using Python, Django and MySQL.
The system uses QR codes to record employee attendance.

## Technologies Used
- Python
- Django
- MySQL
- HTML, CSS, JavaScript (if used)
- PyCharm
- Windows

## Features
- Employee Login
- Admin Login and Dashboard
- QR Code-Based Attendance
- Attendance History
- Duplicate Attendance Validation
- MySQL Database Integration

## Project Structure
qr_attendance/
│
├── attendance/
│   ├── migrations/
│   ├── static/
│   │   └── attendance/
│   │       ├── css/
│   │       │   └── style.css
│   │       └── images/
│   │           └── bg.png
│   │
│   ├── templates/
│   │   └── attendance/
│   │       ├── admin_home.html
│   │       ├── admin_login.html
│   │       ├── attendance.html
│   │       ├── base.html
│   │       ├── employee_activation.html
│   │       ├── employee_home.html
│   │       ├── employee_login.html
│   │       └── ...
│   │
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── decorators.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── .env.example
├── .gitignore
├── README.md
├── main.py
├── manage.py
└── requirements.txt

## Installation and Setup

1. Clone the repository.
2. Create a virtual environment.
3. Install dependencies.
4. Configure the MySQL database.
5. Configure environment variables.
6. Run database migrations.
7. Start the Django development server.

## Run the Project

python manage.py migrate

python manage.py runserver

# Screenshorts 
Home Page -
<img width="1531" height="727" alt="Screenshot 2026-11-28 122920" src="https://github.com/user-attachments/assets/285e915e-54fd-474c-8df3-15bad9587694" />

Login Page - 
<img width="1533" height="723" alt="Screenshot 2026-11-28 123143" src="https://github.com/user-attachments/assets/fe0257b1-a754-4e61-88c2-696ca7cb5cd4" />

Admin dashboard - 
<img width="1535" height="737" alt="Screenshot 2026-11-28 123110" src="https://github.com/user-attachments/assets/99b9ade0-92da-4659-b3ba-7bf924bcdec1" />

Attendance logs - 
<img width="1532" height="743" alt="Screenshot 2026-11-28 123125" src="https://github.com/user-attachments/assets/08c28ac5-ddfa-4410-a139-8def30d3948f" />

QR Code - 
<img width="658" height="423" alt="Screenshot 2026-11-28 123612" src="https://github.com/user-attachments/assets/f0a4df6c-7e06-41b3-a70b-ae93106127f3" />

Attendance - 
<img width="1535" height="741" alt="Screenshot 2026-11-28 123158" src="https://github.com/user-attachments/assets/8b9a6cb0-1a26-4929-a61e-cc7bfd2f330c" />


## Author
Sneha Gurram
