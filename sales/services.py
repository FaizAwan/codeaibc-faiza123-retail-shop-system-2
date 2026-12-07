"""POS sale service: the single place where a sale changes stock and money.

Everything runs inside ONE database transaction. Products are locked with
select_for_update so two cashiers can never oversell the same item.
"""
from decimal import Decimal

from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from catalog.models import Product
from core.utils import money
from inventory.services import record_movement

from .models import CashMovement, CashSession, Payment, Sale, SaleItem


class SaleError(Exception):
    def __init__(self, message, errors=None):
        super().__init__(message)
        self.message = message
        self.errors = errors or {}


# ---------- cash sessions ----------

@transaction.atomic
def open_session(tenant, user, opening_float):
    if CashSession.objects.for_tenant(tenant).filter(cashier=user, closed_at__isnull=True).exists():
        raise SaleError("You already have an open cash session.")
    return CashSession.objects.create(tenant=tenant, cashier=user,
                                      opening_float=money(opening_float))


def current_session(tenant, user):
    return CashSession.objects.for_tenant(tenant).filter(
        cashier=user, closed_at__isnull=True).first()


@transaction.atomic
def add_cash_movement(tenant, user, session, direction, amount, reason):
    session = CashSession.objects.for_tenant(tenant).select_for_update().get(pk=session.pk)
    if not session.is_open:
        raise SaleError("This cash session is closed.")
    amt = money(amount)
    if amt <= 0:
        raise SaleError("Amount must be greater than zero.", {"amount": ["Invalid amount."]})
    return CashMovement.objects.create(tenant=tenant, session=session, direction=direction,
                                       amount=amt, reason=reason, user=user)


# ---------- reconciliation (single source of truth) ----------

def expected_cash_for_session(session):
    """Expected cash = opening float + cash sales - cash change given - cash refunds
                        + cash in - cash out.

    This SAME function feeds the daily report, so the two always agree.
    """
    tenant = session.tenant
    payments = Payment.objects.for_tenant(tenant).filter(
        sale__cash_session=session, method=Payment.Method.CASH, sale__status=Sale.Status.COMPLETED)
    cash_sales = Decimal("0.00")
    change = Decimal("0.00")
    refunds = Decimal("0.00")
    for p in payments:
        if p.is_refund:
            refunds += p.amount
        else:
            cash_sales += p.amount
            change += p.change_given
    cash_in = sum((m.amount for m in session.movements.filter(direction="in")), Decimal("0.00"))
    cash_out = sum((m.amount for m in session.movements.filter(direction="out")), Decimal("0.00"))
    return money(session.opening_float + cash_sales - change - refunds + cash_in - cash_out)


@transaction.atomic
def close_session(tenant, session, counted_cash, notes=""):
    session = CashSession.objects.for_tenant(tenant).select_for_update().get(pk=session.pk)
    if not session.is_open:
        raise SaleError("Session already closed.")
    expected = expected_cash_for_session(session)
    counted = money(counted_cash)
    session.expected_cash = expected
    session.counted_cash = counted
    session.variance = money(counted - expected)
    session.closed_at = timezone.now()
    session.notes = notes[:255]
    session.save()
    return session


# ---------- sales ----------

def _next_invoice_number(tenant):
    last = Sale.objects.for_tenant(tenant).aggregate(m=Max("invoice_number"))["m"] or 0
    return last + 1


@transaction.atomic
def complete_sale(tenant, cashier, cart, customer=None, discount_pct=Decimal("0"), payments=None):
    """cart: list of {product_id, quantity, discount}
    payments: list of {method, amount, amount_tendered, reference}
    """
    session = current_session(tenant, cashier)
    if session is None:
        raise SaleError("Open a cash session before selling.")
    if not cart:
        raise SaleError("The cart is empty.", {"cart": ["Add at least one item."]})

    # Lock products in a stable order (avoid deadlocks) and check stock.
    ids = sorted({int(line["product_id"]) for line in cart})
    locked = {p.id: p for p in Product.objects.for_tenant(tenant).select_for_update()
              .filter(id__in=ids, is_deleted=False, is_active=True)}
    if len(locked) != len(ids):
        raise SaleError("A product in the cart is unavailable.")

    needed = {}
    for line in cart:
        needed[int(line["product_id"])] = needed.get(int(line["product_id"]), 0) + int(line["quantity"])
    if not tenant.allow_negative_stock:
        short = [f"{locked[pid].name} (have {locked[pid].stock_quantity})"
                 for pid, qty in needed.items() if locked[pid].stock_quantity < qty]
        if short:
            raise SaleError("Not enough stock: " + ", ".join(short),
                            {"cart": ["Insufficient stock."]})

    subtotal = Decimal("0.00")
    tax_total = Decimal("0.00")
    cost_total = Decimal("0.00")
    items_data = []
    for line in cart:
        p = locked[int(line["product_id"])]
        qty = int(line["quantity"])
        if qty <= 0:
            raise SaleError("Quantity must be at least 1.")
        line_disc = money(line.get("discount", 0))
        gross = money(p.sale_price * qty)
        net = money(gross - line_disc)
        if net < 0:
            raise SaleError("Discount cannot exceed the line amount.")
        tax = money(net * p.tax_percent / Decimal("100"))
        subtotal += gross
        tax_total += tax
        cost_total += money(p.cost_price * qty)
        items_data.append((p, qty, line_disc, net + tax, tax, gross))

    overall_disc = money(subtotal * Decimal(discount_pct) / Decimal("100"))
    grand_total = money(subtotal - overall_disc + tax_total)
    total_disc = money(sum((i[2] for i in items_data), Decimal("0")) + overall_disc)

    # Payments must cover the grand total.
    payments = payments or []
    paid = Decimal("0.00")
    for pay in payments:
        paid += money(pay["amount"])
    if paid < grand_total:
        raise SaleError("Payment is less than the total.",
                        {"payments": [f"Paid {paid}, total is {grand_total}."]})

    sale = Sale.objects.create(
        tenant=tenant, invoice_number=_next_invoice_number(tenant), cashier=cashier,
        customer=customer, cash_session=session, subtotal=subtotal, discount=total_disc,
        tax=tax_total, grand_total=grand_total, cost_total=cost_total,
    )
    for p, qty, line_disc, line_total, tax, gross in items_data:
        SaleItem.objects.create(
            sale=sale, product=p, product_name=p.name, quantity=qty,
            unit_price=p.sale_price, cost_price=p.cost_price, discount=line_disc,
            tax_percent=p.tax_percent, line_total=line_total,
        )
        record_movement(tenant, p, "sale", -qty, f"Invoice #{sale.invoice_number}", cashier,
                        allow_negative=tenant.allow_negative_stock, lock=False)

    remaining_change = money(paid - grand_total)
    for idx, pay in enumerate(payments):
        method = pay["method"]
        amt = money(pay["amount"])
        tendered = money(pay.get("amount_tendered", amt))
        change = Decimal("0.00")
        if method == "cash" and idx == len(payments) - 1 and remaining_change > 0:
            change = remaining_change
        Payment.objects.create(
            tenant=tenant, sale=sale, method=method, amount=amt,
            amount_tendered=tendered, change_given=change,
            reference=(pay.get("reference") or "")[:120],
        )
    return sale


@transaction.atomic
def void_sale(tenant, sale_id, user, reason):
    """Void a completed sale: restores stock, keeps the record (audit trail)."""
    sale = Sale.objects.for_tenant(tenant).select_for_update().get(pk=sale_id)
    if sale.status != Sale.Status.COMPLETED:
        raise SaleError("Only completed sales can be voided.")
    for item in sale.items.select_related("product"):
        if item.product_id:
            record_movement(tenant, item.product, "return", item.quantity,
                            f"Void invoice #{sale.invoice_number}: {reason}", user, lock=False)
    sale.status = Sale.Status.VOID
    sale.save(update_fields=["status", "updated_at"])
    return sale