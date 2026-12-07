"""Tenant resolution, subscription blocking and security headers."""
from django.shortcuts import redirect
from django.urls import reverse

from core.responses import payment_required

# Paths that stay reachable even when a tenant is unpaid/expired.
ALWAYS_ALLOWED_PREFIXES = (
    "/accounts/",
    "/billing/",
    "/static/",
    "/media/",
    "/platform/",
    "/admin/",
    "/robots.txt",
    "/sitemap.xml",
)


class TenantMiddleware:
    """Attaches request.tenant from the logged-in user.

    Tenant comes ONLY from the authenticated user, never from request data.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        request.tenant = None
        if user and user.is_authenticated and getattr(user, "tenant_id", None):
            request.tenant = user.tenant
        return self.get_response(request)


class SubscriptionMiddleware:
    """Blocks unpaid or expired tenants from app screens and APIs.

    - APIs get HTTP 402 JSON.
    - Pages redirect to the renewal page.
    Super admins (no tenant) are never blocked.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        tenant = getattr(request, "tenant", None)
        if tenant is not None and not path.startswith(ALWAYS_ALLOWED_PREFIXES):
            if not tenant.is_access_allowed():
                if path.startswith("/api/"):
                    return payment_required()
                if path.startswith("/app/"):
                    return redirect(reverse("billing:renew"))
        return self.get_response(request)


class SecurityHeadersMiddleware:
    """Adds a Content-Security-Policy. Strict: no inline scripts/styles."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; style-src 'self'; "
            "script-src 'self'; font-src 'self'; connect-src 'self'; "
            "frame-ancestors 'none'; base-uri 'self'; form-action 'self'",
        )
        response.setdefault("Permissions-Policy", "camera=(self), microphone=()")
        return response