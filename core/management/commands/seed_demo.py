from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from billing.services import ensure_subscription
from catalog.models import Customer, Product
from tenants.models import Tenant


class Command(BaseCommand):
    help = "Create a demo tenant with an owner, a cashier and sample products."

    def handle(self, *args, **options):
        tenant, _ = Tenant.objects.get_or_create(
            slug="demo-shop",
            defaults={"name": "Demo Shop", "email": "owner@demo.pk", "phone": "0300-0000000",
                      "address": "Main Bazaar, Lahore", "status": "active",
                      "paid_until": timezone.now() + timedelta(days=30)},
        )
        ensure_subscription(tenant)
        owner, created = User.objects.get_or_create(
            username="owner@demo.pk",
            defaults={"email": "owner@demo.pk", "role": "owner", "tenant": tenant,
                      "first_name": "Demo", "last_name": "Owner"},
        )
        if created:
            owner.set_password("Demo@12345")
            owner.save()
        cashier, created = User.objects.get_or_create(
            username="cashier@demo.pk",
            defaults={"email": "cashier@demo.pk", "role": "cashier", "tenant": tenant,
                      "first_name": "Demo", "last_name": "Cashier"},
        )
        if created:
            cashier.set_password("Demo@12345")
            cashier.save()

        samples = [
            ("Tapal Danedar 190g", "TEA-190", "8901001", "Grocery", "7.5", "320", "280", 40),
            ("Olpers Milk 1L", "MLK-1L", "8901002", "Dairy", "5", "235", "210", 60),
            ("Dettol Soap 75g", "SOP-75", "8901003", "Personal", "18", "95", "70", 25),
            ("Surf Excel 1kg", "DET-1KG", "8901004", "Household", "17", "480", "410", 12),
            ("Nescafe Classic 50g", "COF-50", "8901005", "Beverages", "0", "650", "560", 3),
        ]
        for name, sku, barcode, cat, tax, sale, cost, qty in samples:
            Product.objects.get_or_create(
                tenant=tenant, sku=sku,
                defaults={"name": name, "barcode": barcode, "category": cat,
                          "tax_percent": Decimal(tax), "sale_price": Decimal(sale),
                          "cost_price": Decimal(cost), "stock_quantity": qty,
                          "low_stock_threshold": 5},
            )
        Customer.objects.get_or_create(tenant=tenant, name="Walk-in Customer",
                                       defaults={"phone": ""})
        self.stdout.write(self.style.SUCCESS(
            "Demo ready. Owner: owner@demo.pk / Demo@12345 · Cashier: cashier@demo.pk / Demo@12345"))