from django.conf import settings


def app_context(request):
    tenant = getattr(request, "tenant", None)
    return {
        "site_url": settings.SITE_URL,
        "current_tenant": tenant,
        "tenant_access_warning": tenant.expiry_warning() if tenant else None,
    }