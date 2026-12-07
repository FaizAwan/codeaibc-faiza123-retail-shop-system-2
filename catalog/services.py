"""Product and customer services. All lookups are tenant-scoped."""
from django.db import IntegrityError, transaction

from core.utils import money

from .models import Customer, Product


class ServiceError(Exception):
    def __init__(self, message, errors=None):
        super().__init__(message)
        self.message = message
        self.errors = errors or {}


def product_queryset(tenant, q=""):
    qs = Product.objects.for_tenant(tenant).filter(is_deleted=False)
    if q:
        from django.db.models import Q
        qs = qs.filter(Q(name__icontains=q) | Q(sku__icontains=q) | Q(barcode=q))
    return qs


def find_by_barcode(tenant, code):
    """Exact barcode lookup inside the tenant. Returns None if unknown."""
    code = (code or "").strip()
    if not code:
        return None
    return Product.objects.for_tenant(tenant).filter(
        barcode=code, is_deleted=False, is_active=True).first()


def serialize_product(p, include_cost=True):
    data = {
        "id": p.id, "name": p.name, "sku": p.sku, "barcode": p.barcode,
        "category": p.category, "unit": p.unit,
        "sale_price": str(p.sale_price), "tax_percent": str(p.tax_percent),
        "stock_quantity": p.stock_quantity, "low_stock_threshold": p.low_stock_threshold,
        "is_active": p.is_active, "is_low_stock": p.is_low_stock,
    }
    if include_cost:
        data["cost_price"] = str(p.cost_price)
    return data


@transaction.atomic
def create_product(tenant, cleaned):
    try:
        return Product.objects.create(tenant=tenant, **cleaned)
    except IntegrityError:
        raise ServiceError("SKU or barcode already exists in your shop.",
                           {"sku": ["Must be unique in your shop."]})


@transaction.atomic
def update_product(tenant, product_id, cleaned):
    p = Product.objects.for_tenant(tenant).select_for_update().get(pk=product_id, is_deleted=False)
    for k, v in cleaned.items():
        setattr(p, k, v)
    try:
        p.save()
    except IntegrityError:
        raise ServiceError("SKU or barcode already exists in your shop.")
    return p


def soft_delete_product(tenant, product_id):
    p = Product.objects.for_tenant(tenant).get(pk=product_id, is_deleted=False)
    p.is_deleted = True
    p.is_active = False
    p.save(update_fields=["is_deleted", "is_active", "updated_at"])
    return p


def customer_queryset(tenant, q=""):
    from django.db.models import Q
    qs = Customer.objects.for_tenant(tenant).filter(is_deleted=False)
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(phone__icontains=q))
    return qs


def create_customer(tenant, cleaned):
    return Customer.objects.create(tenant=tenant, **cleaned)


def serialize_customer(c):
    return {"id": c.id, "name": c.name, "phone": c.phone,
            "email": c.email, "address": c.address, "notes": c.notes}


def parse_money_fields(cleaned, keys):
    for k in keys:
        if k in cleaned:
            cleaned[k] = money(cleaned[k])
    return cleaned