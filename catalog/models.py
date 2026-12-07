"""Products and customers. Soft delete where history matters."""
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from core.models import TenantModel


class Product(TenantModel):
    name = models.CharField(max_length=160)
    sku = models.CharField(max_length=64)
    barcode = models.CharField(max_length=64, blank=True)
    category = models.CharField(max_length=80, blank=True)
    unit = models.CharField(max_length=20, default="pc")
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"),
                                     validators=[MinValueValidator(Decimal("0"))])
    sale_price = models.DecimalField(max_digits=12, decimal_places=2,
                                     validators=[MinValueValidator(Decimal("0"))])
    tax_percent = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))
    stock_quantity = models.IntegerField(default=0)
    low_stock_threshold = models.IntegerField(default=5)
    is_active = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["name"]
        constraints = [
            # SKU and barcode are unique PER TENANT, not globally.
            models.UniqueConstraint(fields=["tenant", "sku"], name="uniq_product_sku_per_tenant"),
            models.UniqueConstraint(
                fields=["tenant", "barcode"],
                condition=~models.Q(barcode=""),
                name="uniq_product_barcode_per_tenant",
            ),
        ]
        indexes = [
            models.Index(fields=["tenant", "barcode"]),
            models.Index(fields=["tenant", "name"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.sku})"

    @property
    def is_low_stock(self):
        return self.stock_quantity <= self.low_stock_threshold


class Customer(TenantModel):
    name = models.CharField(max_length=160)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    is_deleted = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["name"]
        indexes = [models.Index(fields=["tenant", "phone"])]

    def __str__(self):
        return self.name