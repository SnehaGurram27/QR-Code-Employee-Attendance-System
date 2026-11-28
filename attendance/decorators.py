from functools import wraps

from django.shortcuts import redirect


def employee_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("emp_id"):
            return redirect("employee_login")
        return view(request, *args, **kwargs)

    return wrapper

def admin_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.session.get("admin"):
            return redirect("admin_login")
        return view(request, *args, **kwargs)

    return wrapper
