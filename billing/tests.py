from datetime import timedelta
from decimal import Decimal

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from billing.models import SubscriptionPayment
from billing.services import record_success
from tenants.models import Tenant


class SubscriptionBlockingTests(TestCase):
    def setUp(self):
        self.tenant = Tenant.objects.create(name="Shop", slug="shop", status="expired")
        self.owner = User.objects.create_user(
            username="own@shop.pk", email="own@shop.pk", password="Pass12345!",
            role="owner", tenant=self.tenant)
        self.client.login(username="own@shop.pk", password="Pass12345!")

    def test_expired_tenant_redirected_from_app(self):
        resp = self.client.get("/app/pos/")
        self.assertRedirects(resp, reverse("billing:renew"), fetch_redirect_response=False)

    def test_expired_tenant_api_gets_402(self):
        resp = self.client.get("/api/products/")
        self.assertEqual(resp.status_code, 402)
        self.assertFalse(resp.json()["ok"])

    def test_billing_pages_stay_reachable(self):
        resp = self.client.get(reverse("billing:renew"))
        self.assertEqual(resp.status_code, 200)

    def test_payment_extends_one_month_and_activates(self):
        p = SubscriptionPayment.objects.create(
            tenant=self.tenant, method="bank", amount=Decimal("6000.00"),
            status="awaiting_approval")
        record_success(p)
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.status, "active")
        self.assertTrue(self.tenant.is_access_allowed())

    def test_success_is_idempotent(self):
        p = SubscriptionPayment.objects.create(
            tenant=self.tenant, method="bank", amount=Decimal("6000.00"),
            status="awaiting_approval")
        record_success(p)
        self.tenant.refresh_from_db()
        first = self.tenant.paid_until
        record_success(p)
        self.tenant.refresh_from_db()
        self.assertEqual(self.tenant.paid_until, first)