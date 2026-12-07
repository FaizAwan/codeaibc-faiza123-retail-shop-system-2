"""Role checks. Enforced on the server, never only in the UI."""
from functools import wraps

from django.contrib.auth.decorators import login_required

from core.responses import fail, forbidden


def roles_required(*roles):
    """Allow only users whose role is in `roles`. Returns 403 for JSON/API."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(request, *args, **kwargs):
            if request.user.role not in roles:
                if request.path.startswith("/api/"):
                    return forbidden()
                from django.http import HttpResponseForbidden
                return HttpResponseForbidden("Forbidden")
            return view(request, *args, **kwargs)
        return wrapped
    return decorator


def api_login_required(view):
    """JSON-friendly login check for API views."""
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return fail("Please log in.", status=401)
        return view(request, *args, **kwargs)
    return wrapped