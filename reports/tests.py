from decimal import Decimal

from django.test import TestCase

from accounts.models import User
from catalog.models import Product
from reports.services import daily_report, owner_dashboard
from sales import services
from tenants.models import Tenant


class DashboardTests(TestCase):
    def setUp(self):
        self.t = Tenant.objects.create(name="R", slug="r", status="active",
                                       paid_until="2999-01-01T00:00:00Z")
        self.c = User.objects.create_user(username="c@r", email="c@r", password="Pass12345!",
                                          role="cashier", tenant=self.t)
        self.p = Product.objects.create(tenant=self.t, name="Milk", sku="M1",
                                        sale_price=Decimal("50"), cost_price=Decimal("30"),
                                        stock_quantity=20)

    def test_dashboard_totals(self):
        services.open_session(self.t, self.c, "0")
        services.complete_sale(self.t, self.c, [{"product_id": self.p.id, "quantity": 2}],
                               payments=[{"method": "cash", "amount": "100"}])
        d = owner_dashboard(self.t, __import__("django.utils.timezone").utils.timezone.now().date())
        self.assertEqual(d["sales_total"], Decimal("100.00"))
        self.assertEqual(d["sales_count"], 1)

    def test_daily_report_gross_profit_uses_cost(self):
        services.open_session(self.t, self.c, "0")
        services.complete_sale(self.t, self.c, [{"product_id": self.p.id, "quantity": 2}],
                               payments=[{"method": "cash", "amount": "100"}])
        rep = daily_report(self.t, __import__("django.utils.timezone").utils.timezone.now().date())
        self.assertEqual(rep["cost"], Decimal("60.00"))
        self.assertEqual(rep["gross_profit"], Decimal("40.00"))