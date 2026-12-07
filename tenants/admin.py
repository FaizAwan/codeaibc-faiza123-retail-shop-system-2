from django.contrib import admin

from .models import Tenant


@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ("name", "status", "paid_until")
    list_filter = ("status",)
    search_fields = ("name", "email")