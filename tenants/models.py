"""Tenant = one shop. Subscription status drives access."""
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Tenant(models.Model):
    class Status(models.TextChoices):
        PENDING_PAYMENT = "pending_payment", "Pending payment"
        TRIAL = "trial", "Trial"
        ACTIVE = "active", "Active"
        EXPIRED = "expired", "Expired"
        SUSPENDED = "suspended", "Suspended"

    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=170, unique=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING_PAYMENT, db_index=True
    )
    paid_until = models.DateTimeField(null=True, blank=True)
    trial_until = models.DateTimeField(null=True, blank=True)
    allow_negative_stock = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def is_access_allowed(self, now=None):
        """True when the shop may use the app.

        Rules: suspended/pending never allowed; active or trial allowed
        only until paid_until / trial_until.
        """
        now = now or timezone.now()
        if self.status in (self.Status.SUSPENDED, self.Status.PENDING_PAYMENT):
            return False
        if self.paid_until and self.paid_until >= now:
            return True
        if self.status == self.Status.TRIAL and self.trial_until and self.trial_until >= now:
            return True
        return False

    def expiry_warning(self, now=None):
        """Return days left when within the 3-day warning window, else None."""
        now = now or timezone.now()
        end = self.paid_until if self.paid_until else self.trial_until
        if not end or not self.is_access_allowed(now):
            return None
        remaining = end - now
        if remaining <= timedelta(days=3):
            return max(remaining.days, 0)
        return None

    def extend_one_month(self, now=None):
        """Extend paid_until by one month and mark active."""
        now = now or timezone.now()
        base = self.paid_until if self.paid_until and self.paid_until > now else now
        self.paid_until = base + timedelta(days=30)
        self.status = self.Status.ACTIVE
        self.save(update_fields=["paid_until", "status", "updated_at"])
        return self.paid_until

    @classmethod
    def default_trial_end(cls):
        days = getattr(settings, "TRIAL_DAYS_DEFAULT", 0)
        return timezone.now() + timedelta(days=days) if days else None