from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user. Every user belongs to one tenant, except super admins."""

    class Role(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super Admin"
        OWNER = "owner", "Owner"
        CASHIER = "cashier", "Cashier"

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.OWNER)
    tenant = models.ForeignKey(
        "tenants.Tenant",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="users",
    )
    phone = models.CharField(max_length=30, blank=True)

    def is_owner(self):
        return self.role == self.Role.OWNER

    def is_cashier(self):
        return self.role == self.Role.CASHIER

    def home_url(self):
        from django.urls import reverse
        if self.role == self.Role.SUPER_ADMIN:
            return reverse("superadmin:dashboard")
        if self.role == self.Role.CASHIER:
            return reverse("sales:pos")
        return reverse("reports:owner_dashboard")