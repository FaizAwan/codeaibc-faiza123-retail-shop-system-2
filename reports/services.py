"""Daily report and dashboard numbers.

Cash figures come from the SAME expected_cash_for_session() used when a
cash session closes, so the report and the reconciliation always agree.
"""
from decimal import Decimal

from django.db.models import Count, Sum

from core.utils import money
from sales.models import CashSession, Payment, Sale, SaleItem
from sales.services import expected_cash_for_session


def _sales_on(tenant, day, cashier=None):
    qs = Sale.objects.for_tenant(tenant).filter(sold_at__date=day)
    if cashier is not None:
        qs = qs.filter(cashier=cashier)
    return qs


def daily_report(tenant, day, cashier=None, include_cost=True):
    sales = _sales_on(tenant, day, cashier)
    completed = sales.filter(status=Sale.Status.COMPLETED)
    agg = completed.aggregate(gross=Sum("subtotal"), disc=Sum("discount"),
                              tax=Sum("tax"), net=Sum("grand_total"),
                              cost=Sum("cost_total"), count=Count("id"))
    voided = sales.filter(status=Sale.Status.VOID).aggregate(v=Sum("grand_total"))["v"] or Decimal("0")
    refunds = Payment.objects.for_tenant(tenant).filter(
        sale__in=completed, is_refund=True).aggregate(r=Sum("amount"))["r"] or Decimal("0")

    by_method = {}
    for row in Payment.objects.for_tenant(tenant).filter(sale__in=completed) \
            .values("method").annotate(total=Sum("amount")):
        by_method[row["method"]] = money(row["total"])

    items = SaleItem.objects.filter(sale__in=completed).values("product_name") \
        .annotate(qty=Sum("quantity"), total=Sum("line_total")).order_by("-qty")[:50]

    sessions = CashSession.objects.for_tenant(tenant).filter(opened_at__date=day)
    if cashier is not None:
        sessions = sessions.filter(cashier=cashier)
    cash_sessions = []
    for s in sessions:
        expected = s.expected_cash if s.closed_at else expected_cash_for_session(s)
        cash_sessions.append({
            "id": s.id, "cashier": s.cashier.username, "opening": s.opening_float,
            "expected": expected, "counted": s.counted_cash, "variance": s.variance,
        })

    cash_total = by_method.get("cash", Decimal("0.00"))
    # Cash total used for reconciliation: sum of expected cash across the day's sessions.
    cash_recon_total = sum((s["expected"] for s in cash_sessions), Decimal("0.00"))

    report = {
        "date": day,
        "sales_count": agg["count"] or 0,
        "gross": money(agg["gross"]), "discounts": money(agg["disc"]),
        "tax": money(agg["tax"]), "net": money(agg["net"]),
        "voided_total": money(voided), "refunds": money(refunds),
        "by_method": by_method, "cash_total": cash_total,
        "cash_reconciled_total": money(cash_recon_total),
        "items": list(items), "cash_sessions": cash_sessions,
    }
    if include_cost:
        cost = money(agg["cost"])
        report["cost"] = cost
        report["gross_profit"] = money((agg["net"] or 0) - (agg["tax"] or 0) - cost)
    return report


def owner_dashboard(tenant, day):
    completed = _sales_on(tenant, day).filter(status=Sale.Status.COMPLETED)
    agg = completed.aggregate(total=Sum("grand_total"), n=Count("id"))
    total = money(agg["total"])
    n = agg["n"] or 0
    avg = money(total / n) if n else Decimal("0.00")
    cash = Payment.objects.for_tenant(tenant).filter(sale__in=completed, method="cash") \
        .aggregate(s=Sum("amount"))["s"] or Decimal("0")
    digital = money(total - cash)
    return {"sales_total": total, "sales_count": n, "average_sale": avg,
            "cash_total": money(cash), "digital_total": digital}