"""Stock changes. Every change writes a StockMovement (audit trail)."""
from django.db import transaction

from catalog.models import Product

from .models import StockMovement


@transaction.atomic
def record_movement(tenant, product, kind, quantity_change, reason, user,
                    allow_negative=False, lock=True):
    """Change stock and log it. Pass lock=False when the caller already holds the row lock."""
    if lock:
        product = Product.objects.for_tenant(tenant).select_for_update().get(pk=product.pk)
    new_qty = product.stock_quantity + quantity_change
    if new_qty < 0 and not allow_negative:
        from sales.services import SaleError
        raise SaleError(f"Not enough stock for {product.name}.")
    product.stock_quantity = new_qty
    product.save(update_fields=["stock_quantity", "updated_at"])
    return StockMovement.objects.create(
        tenant=tenant, product=product, kind=kind, quantity_change=quantity_change,
        reason=reason[:255], user=user,
    )


def stock_in(tenant, product, quantity, reason, user):
    if quantity <= 0:
        raise ValueError("Quantity must be positive.")
    return record_movement(tenant, product, StockMovement.Kind.PURCHASE, quantity,
                           reason or "Stock in", user)


def adjust(tenant, product, delta, reason, user):
    if not reason.strip():
        raise ValueError("A reason is required for adjustments.")
    return record_movement(tenant, product, StockMovement.Kind.ADJUSTMENT, delta,
                           reason.strip(), user, allow_negative=True)