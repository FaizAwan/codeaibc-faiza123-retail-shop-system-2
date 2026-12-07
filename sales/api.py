"""POS JSON API: open session, scan/add to cart, complete sale, close session."""
from decimal import Decimal, InvalidOperation

from django.views.decorators.http import require_http_methods

from core.permissions import api_login_required
from core.responses import fail, ok
from core.utils import money, parse_json
from catalog.models import Customer

from . import services
from .models import CashSession, Sale


def _serialize_sale(sale):
    return {
        "id": sale.id, "invoice_number": sale.invoice_number,
        "grand_total": str(sale.grand_total), "subtotal": str(sale.subtotal),
        "discount": str(sale.discount), "tax": str(sale.tax),
        "status": sale.status, "sold_at": sale.sold_at.isoformat(),
        "cashier": sale.cashier.get_full_name() or sale.cashier.username,
        "payments": [{"method": p.method, "amount": str(p.amount),
                      "change_given": str(p.change_given)} for p in sale.payments.all()],
        "items": [{"name": i.product_name, "quantity": i.quantity,
                   "unit_price": str(i.unit_price), "line_total": str(i.line_total)}
                  for i in sale.items.all()],
    }


@api_login_required
def session_status(request):
    s = services.current_session(request.tenant, request.user)
    if not s:
        return ok({"open": False})
    return ok({"open": True, "id": s.id, "opening_float": str(s.opening_float),
               "opened_at": s.opened_at.isoformat()})


@api_login_required
@require_http_methods(["POST"])
def session_open(request):
    data = parse_json(request) or {}
    try:
        s = services.open_session(request.tenant, request.user, data.get("opening_float", 0))
    except services.SaleError as e:
        return fail(e.message, e.errors)
    return ok({"id": s.id}, "Cash session opened.", 201)


@api_login_required
@require_http_methods(["POST"])
def session_movement(request):
    data = parse_json(request) or {}
    s = services.current_session(request.tenant, request.user)
    if not s:
        return fail("No open cash session.")
    try:
        services.add_cash_movement(request.tenant, request.user, s,
                                   data.get("direction", "in"),
                                   data.get("amount", 0), data.get("reason", "").strip()[:160])
    except services.SaleError as e:
        return fail(e.message, e.errors)
    return ok(None, "Cash movement recorded.")


@api_login_required
@require_http_methods(["POST"])
def session_close(request):
    data = parse_json(request) or {}
    s = services.current_session(request.tenant, request.user)
    if not s:
        return fail("No open cash session.")
    try:
        s = services.close_session(request.tenant, s, data.get("counted_cash", 0),
                                   data.get("notes", ""))
    except services.SaleError as e:
        return fail(e.message, e.errors)
    return ok({"expected_cash": str(s.expected_cash), "counted_cash": str(s.counted_cash),
               "variance": str(s.variance)}, "Session closed.")


@api_login_required
@require_http_methods(["POST"])
def sale_create(request):
    data = parse_json(request)
    if data is None:
        return fail("Invalid JSON.")
    customer = None
    if data.get("customer_id"):
        customer = Customer.objects.for_tenant(request.tenant).filter(
            pk=data["customer_id"], is_deleted=False).first()
        if customer is None:
            return fail("Customer not found.", status=404)
    try:
        discount_pct = Decimal(str(data.get("discount_pct", "0")))
    except InvalidOperation:
        return fail("Invalid discount.", {"discount_pct": ["Invalid number."]})
    try:
        sale = services.complete_sale(
            request.tenant, request.user, data.get("cart", []), customer,
            discount_pct, data.get("payments", []))
    except services.SaleError as e:
        return fail(e.message, e.errors)
    except (KeyError, ValueError, TypeError):
        return fail("Cart or payment data is invalid.")
    sale = Sale.objects.for_tenant(request.tenant).prefetch_related(
        "items", "payments").select_related("cashier").get(pk=sale.pk)
    return ok(_serialize_sale(sale), "Sale completed.", 201)


@api_login_required
def sale_detail(request, pk):
    sale = Sale.objects.for_tenant(request.tenant).prefetch_related(
        "items", "payments").select_related("cashier").filter(pk=pk).first()
    if not sale:
        return fail("Sale not found.", status=404)
    if request.user.role == "cashier" and sale.cashier_id != request.user.id:
        return fail("Sale not found.", status=404)
    return ok(_serialize_sale(sale))


@api_login_required
@require_http_methods(["POST"])
def sale_void(request, pk):
    if request.user.role != "owner":
        from core.responses import forbidden
        return forbidden()
    data = parse_json(request) or {}
    try:
        services.void_sale(request.tenant, pk, request.user, data.get("reason", "Voided"))
    except Sale.DoesNotExist:
        return fail("Sale not found.", status=404)
    except services.SaleError as e:
        return fail(e.message, e.errors)
    return ok(None, "Sale voided and stock restored.")