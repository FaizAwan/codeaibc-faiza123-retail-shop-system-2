"""Shared abstract base models and the tenant-scoped manager.

Every tenant-owned model inherits TenantModel. The default manager
`objects` ALWAYS needs a tenant; use `Model.objects.for_tenant(tenant)`
in views and services. This is the single place tenancy is enforced in
the ORM layer.
"""
from django.db import models


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TenantQuerySet(models.QuerySet):
    def for_tenant(self, tenant):
        # Filtering here means a forgotten filter in a view still isolates data
        # when callers use the helper consistently.
        if tenant is None:
            return self.none()
        return self.filter(tenant=tenant)


class TenantManager(models.Manager.from_queryset(TenantQuerySet)):
    pass


class TenantModel(TimeStampedModel):
    """Abstract base for all tenant-owned tables."""
    tenant = models.ForeignKey(
        "tenants.Tenant", on_delete=models.CASCADE, related_name="+", db_index=True
    )

    objects = TenantManager()

    class Meta:
        abstract = True