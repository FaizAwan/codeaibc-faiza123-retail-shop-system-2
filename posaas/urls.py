from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path

from website.sitemaps import sitemaps

urlpatterns = [
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("robots.txt", lambda r: HttpResponse(
        "User-agent: *\nAllow: /\nDisallow: /app/\nDisallow: /accounts/\n"
        "Disallow: /platform/\nDisallow: /api/\n"
        f"Sitemap: {settings.SITE_URL}/sitemap.xml\n",
        content_type="text/plain")),
    path("accounts/", include("accounts.urls")),
    path("billing/", include("billing.urls")),
    path("app/", include("sales.urls")),
    path("app/", include("catalog.urls")),
    path("app/", include("inventory.urls")),
    path("app/", include("reports.urls")),
    path("api/", include("catalog.api_urls")),
    path("api/", include("sales.api_urls")),
    path("api/", include("inventory.api_urls")),
    path("api/", include("reports.api_urls")),
    path("platform/", include("superadmin.urls")),
    path("", include("website.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])