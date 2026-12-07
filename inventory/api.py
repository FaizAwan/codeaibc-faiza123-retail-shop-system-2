from django.views.decorators.http import require_http_methods

from catalog.models import Product
from core.permissions import api_login_required
from core.responses import fail, forbidden, ok
from core.utils import int_or, parse_json

from . import services
from .models import StockMovement


@api_login_required
def movements_list(request):
    if request.user.role != "owner":
        return forbidden()
    qs = StockMovement.objects.for_tenant(request.tenant).select_related("product", "user")
    pid = request.GET.get("product_id")
    if pid:
        qs = qs.filter(product_id=int_or(pid))
    items = [{"id": m.id, "product": m.product.name, "kind": m.kind,
              "change": m.quantity_change, "reason": m.reason,
              "user": m.user.username if m.user else "",
              "at": m.created_at.isoformat()} for m in qs[:200]]
    return ok({"items": items})


@api_login_required
@require_http_methods(["POST"])
def stock_in(request):
    if request.user.role != "owner":
        return forbidden()
    data = parse_json(request) or {}
    product = Product.objects.for_tenant(request.tenant).filter(
        pk=int_or(data.get("product_id")), is_deleted=False).first()
    if not product:
        return fail("Product not found.", status=404)
    try:
        services.stock_in(request.tenant, product, int_or(data.get("quantity")),
                          data.get("reason", ""), request.user)
    except ValueError as e:
        return fail(str(e), {"quantity": [str(e)]})
    except Exception as e:  # SaleError from record_movement
        return fail(getattr(e, "message", str(e)))
    return ok(None, "Stock added.")


@api_login_required
@require_http_methods(["POST"])
def stock_adjust(request):
    if request.user.role != "owner":
        return forbidden()
    data = parse_json(request) or {}
    product = Product.objects.for_tenant(request.tenant).filter(
        pk=int_or(data.get("product_id")), is_deleted=False).first()
    if not product:
        return fail("Product not found.", status=404)
    try:
        services.adjust(request.tenant, product, int_or(data.get("delta")),
                        data.get("reason", ""), request.user)
    except ValueError as e:
        return fail(str(e), {"reason": [str(e)]})
    return ok(None, "Stock adjusted.")