from decimal import Decimal

from django.test import TestCase

from accounts.models import User
from catalog.models import Product
from inventory import services
from tenants.models import Tenant


class StockTests(TestCase):
    def setUp(self):
        self.t = Tenant.objects.create(name="I", slug="i", status="active",
                                       paid_until="2999-01-01T00:00:00Z")
        self.owner = User.objects.create_user(username="o@i", email="o@i", password="Pass12345!",
                                              role="owner", tenant=self.t)
        self.p = Product.objects.create(tenant=self.t, name="Rice", sku="R1",
                                        sale_price=Decimal("10"), stock_quantity=5)

    def test_stock_in_increases_and_logs(self):
        services.stock_in(self.t, self.p, 10, "delivery", self.owner)
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock_quantity, 15)

    def test_adjustment_requires_reason(self):
        with self.assertRaises(ValueError):
            services.adjust(self.t, self.p, -1, "  ", self.owner)