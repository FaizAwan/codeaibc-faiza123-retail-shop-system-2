import json
from decimal import Decimal

from django.test import TestCase

from accounts.models import User
from catalog.models import Product
from inventory.models import StockMovement
from reports.services import daily_report
from sales import services
from sales.models import Sale
from tenants.models import Tenant


class SaleAndReconciliationTests(TestCase):
    def setUp(self):
        self.t = Tenant.objects.create(name="S", slug="s", status="active",
                                       paid_until="2999-01-01T00:00:00Z")
        self.cashier = User.objects.create_user(username="c@s", email="c@s",
                                                password="Pass12345!", role="cashier", tenant=self.t)
        self.p = Product.objects.create(tenant=self.t, name="Tea", sku="T1", barcode="111",
                                        sale_price=Decimal("100"), cost_price=Decimal("60"),
                                        tax_percent=Decimal("0"), stock_quantity=10)

    def test_sale_reduces_stock_and_writes_movement(self):
        services.open_session(self.t, self.cashier, "1000")
        services.complete_sale(self.t, self.cashier,
                               [{"product_id": self.p.id, "quantity": 3}],
                               payments=[{"method": "cash", "amount": "300", "amount_tendered": "500"}])
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 7)
        self.assertTrue(StockMovement.objects.filter(product=self.p, quantity_change=-3).exists())

    def test_cannot_oversell(self):
        services.open_session(self.t, self.cashier, "0")
        with self.assertRaises(services.SaleError):
            services.complete_sale(self.t, self.cashier,
                                   [{"product_id": self.p.id, "quantity": 99}],
                                   payments=[{"method": "cash", "amount": "9999"}])
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 10)

    def test_sale_requires_open_session(self):
        with self.assertRaises(services.SaleError):
            services.complete_sale(self.t, self.cashier,
                                   [{"product_id": self.p.id, "quantity": 1}],
                                   payments=[{"method": "cash", "amount": "100"}])

    def test_void_restores_stock(self):
        services.open_session(self.t, self.cashier, "0")
        sale = services.complete_sale(self.t, self.cashier,
                                      [{"product_id": self.p.id, "quantity": 4}],
                                      payments=[{"method": "cash", "amount": "400"}])
        owner = User.objects.create_user(username="o@s", email="o@s", password="Pass12345!",
                                         role="owner", tenant=self.t)
        services.void_sale(self.t, sale.id, owner, "wrong item")
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 10)
        self.assertEqual(Sale.objects.get(pk=sale.pk).status, "void")

    def test_reconciliation_matches_daily_report(self):
        """Expected cash at close must equal the report's cash total for the session."""
        session = services.open_session(self.t, self.cashier, "1000")
        services.complete_sale(self.t, self.cashier,
                               [{"product_id": self.p.id, "quantity": 2}],  # 200
                               payments=[{"method": "cash", "amount": "500", "amount_tendered": "500"}])
        # change given = 300 ; expected = 1000 + 200 - 300 = 900 (no movements)
        services.add_cash_movement(self.t, self.cashier, session, "in", "50", "top-up")
        services.add_cash_movement(self.t, self.cashier, session, "out", "20", "tea boy")
        closed = services.close_session(self.t, session, "930")
        # expected = 1000 + 200 - 300 + 50 - 20 = 930 ... change is 300 => 900 + 50 - 20 = 930
        self.assertEqual(closed.expected_cash, Decimal("930.00"))
        self.assertEqual(closed.variance, Decimal("0.00"))

        report = daily_report(self.t, session.opened_at.date())
        self.assertEqual(report["cash_total"], Decimal("930.00"))
        self.assertEqual(report["cash_sessions"][0]["expected"], closed.expected_cash)

    def test_variance_is_recorded(self):
        session = services.open_session(self.t, self.cashier, "500")
        closed = services.close_session(self.t, session, "480")
        self.assertEqual(closed.variance, Decimal("-20.00"))

    def test_api_sale_flow(self):
        self.client.login(username="c@s", password="Pass12345!")
        self.client.post("/api/pos/session/open/", data=json.dumps({"opening_float": 100}),
                         content_type="application/json")
        resp = self.client.post("/api/sales/create/", data=json.dumps({
            "cart": [{"product_id": self.p.id, "quantity": 1}],
            "payments": [{"method": "cash", "amount": 100, "amount_tendered": 200}],
        }), content_type="application/json")
        self.assertEqual(resp.status_code, 201)
        self.assertTrue(resp.json()["ok"])