import json
from decimal import Decimal

from django.test import TestCase

from accounts.models import User
from catalog.models import Product
from tenants.models import Tenant


def make_tenant(name, slug):
    return Tenant.objects.create(name=name, slug=slug, status="active",
                                 paid_until="2999-01-01T00:00:00Z")


class TenancyIsolationTests(TestCase):
    def setUp(self):
        self.a = make_tenant("A", "a")
        self.b = make_tenant("B", "b")
        self.owner_a = User.objects.create_user(username="oa@a", email="oa@a",
                                                password="Pass12345!", role="owner", tenant=self.a)
        self.owner_b = User.objects.create_user(username="ob@b", email="ob@b",
                                                password="Pass12345!", role="owner", tenant=self.b)
        self.prod_b = Product.objects.create(tenant=self.b, name="Secret B", sku="B1",
                                             barcode="999", sale_price=Decimal("100"))

    def test_tenant_a_cannot_read_b_product_by_id_update_or_delete(self):
        self.client.login(username="oa@a", password="Pass12345!")
        resp = self.client.post(f"/api/products/{self.prod_b.pk}/update/",
                                data=json.dumps({"name": "hacked"}),
                                content_type="application/json")
        self.assertEqual(resp.status_code, 404)
        resp = self.client.post(f"/api/products/{self.prod_b.pk}/delete/")
        self.assertEqual(resp.status_code, 404)
        self.prod_b.refresh_from_db()
        self.assertEqual(self.prod_b.name, "Secret B")
        self.assertFalse(self.prod_b.is_deleted)

    def test_search_never_returns_other_tenant(self):
        self.client.login(username="oa@a", password="Pass12345!")
        resp = self.client.get("/api/products/?q=Secret")
        self.assertEqual(resp.json()["data"]["total"], 0)

    def test_barcode_lookup_is_scoped(self):
        self.client.login(username="oa@a", password="Pass12345!")
        resp = self.client.get("/api/products/barcode/999/")
        self.assertEqual(resp.status_code, 404)

    def test_same_sku_allowed_in_different_tenants(self):
        Product.objects.create(tenant=self.a, name="X", sku="B1", sale_price=Decimal("1"))
        self.assertEqual(Product.objects.filter(sku="B1").count(), 2)

    def test_sku_unique_within_tenant(self):
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError), transaction.atomic():
            Product.objects.create(tenant=self.b, name="dup", sku="B1", sale_price=Decimal("1"))

    def test_cashier_cannot_see_cost_price(self):
        cashier = User.objects.create_user(username="c@b", email="c@b", password="Pass12345!",
                                           role="cashier", tenant=self.b)
        self.client.login(username="c@b", password="Pass12345!")
        resp = self.client.get("/api/products/")
        item = resp.json()["data"]["items"][0]
        self.assertNotIn("cost_price", item)
        self.assertIsNotNone(cashier.pk)

    def test_cashier_cannot_create_product(self):
        User.objects.create_user(username="c2@b", email="c2@b", password="Pass12345!",
                                 role="cashier", tenant=self.b)
        self.client.login(username="c2@b", password="Pass12345!")
        resp = self.client.post("/api/products/create/",
                                data=json.dumps({"name": "x", "sku": "Z", "sale_price": "1"}),
                                content_type="application/json")
        self.assertEqual(resp.status_code, 403)