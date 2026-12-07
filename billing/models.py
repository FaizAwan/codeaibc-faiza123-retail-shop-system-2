"""Plans, subscriptions and subscription payments."""
from django.conf import settings
from django.db import models

from core.models import TimeStampedModel


class Plan(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    price_pkr = models.DecimalField(max_digits=10, decimal_places=2)
    is_active = models.BooleanField(default=True)
    description = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.name} (PKR {self.price_pkr}/mo)"


class Subscription(TimeStampedModel):
    tenant = models.OneToOneField(
        "tenants.Tenant", on_delete=models.CASCADE, related_name="subscription"
    )
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT, related_name="subscriptions")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.tenant} - {self.plan}"


class SubscriptionPayment(TimeStampedModel):
    class Method(models.TextChoices):
        JAZZCASH = "jazzcash", "JazzCash"
        EASYPAISA = "easypaisa", "EasyPaisa"
        CARD = "card", "Card"
        BANK = "bank", "Bank transfer"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        AWAITING_APPROVAL = "awaiting_approval", "Awaiting approval"
        SUCCESS = "success", "Success"
        FAILED = "failed", "Failed"
        REJECTED = "rejected", "Rejected"

    tenant = models.ForeignKey(
        "tenants.Tenant", on_delete=models.CASCADE, related_name="subscription_payments", db_index=True
    )
    method = models.CharField(max_length=20, choices=Method.choices)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    reference = models.CharField(max_length=120, blank=True)
    # Gateway transaction id, unique so a callback can never be applied twice.
    gateway_txn_id = models.CharField(max_length=120, blank=True, unique=True, null=True)
    proof_file = models.FileField(upload_to="billing/proofs/%Y/%m/", blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    note = models.CharField(max_length=255, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name="approved_payments",
    )
    processed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["tenant", "status"])]

    def __str__(self):
        return f"{self.tenant} {self.method} {self.amount} [{self.status}]"