"""Business logic for subscriptions. Keeps views thin and testable."""
from decimal import Decimal

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from core.utils import money

from .models import Plan, Subscription, SubscriptionPayment


def get_default_plan():
    plan, _ = Plan.objects.get_or_create(
        name="Standard",
        defaults={"price_pkr": Decimal(settings.PLAN_PRICE_PKR),
                  "description": "Full POS, reports and multi-user access"},
    )
    return plan


@transaction.atomic
def record_success(payment: SubscriptionPayment, approver=None):
    """Mark a payment successful and extend the tenant's paid period by one month.

    Idempotent: a payment already SUCCESS is not extended twice.
    """
    if payment.status == SubscriptionPayment.Status.SUCCESS:
        return payment
    payment = SubscriptionPayment.objects.select_for_update().get(pk=payment.pk)
    if payment.status == SubscriptionPayment.Status.SUCCESS:
        return payment
    payment.status = SubscriptionPayment.Status.SUCCESS
    payment.approved_by = approver
    payment.processed_at = timezone.now()
    payment.save(update_fields=["status", "approved_by", "processed_at", "updated_at"])
    payment.tenant.extend_one_month()
    return payment


def create_bank_payment(tenant, reference, proof_file):
    """Owner submits bank transfer proof. Awaits super admin approval."""
    return SubscriptionPayment.objects.create(
        tenant=tenant,
        method=SubscriptionPayment.Method.BANK,
        amount=money(settings.PLAN_PRICE_PKR),
        reference=reference,
        proof_file=proof_file,
        status=SubscriptionPayment.Status.AWAITING_APPROVAL,
    )


def ensure_subscription(tenant):
    plan = get_default_plan()
    sub, _ = Subscription.objects.get_or_create(tenant=tenant, defaults={"plan": plan})
    return sub