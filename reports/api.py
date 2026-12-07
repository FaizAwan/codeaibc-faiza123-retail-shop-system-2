import csv
from datetime import date

from django.http import HttpResponse
from django.utils.dateparse import parse_date

from core.permissions import api_login_required
from core.responses import forbidden, ok
from core.utils import int_or
from inventory.models import StockMovement

from .services import daily_report, owner_dashboard


def _parse_day(raw):
    return parse_date(raw) if raw else date.today()


@api_login_required
def dashboard(request):
    if request.user.role != "owner":
        return forbidden()
    day = _parse_day(request.GET.get("date")) or date.today()
    data = owner_dashboard(request.tenant, day)
    return ok({k: str(v) if hasattr(v, "quantize") else v for k, v in data.items()})


@api_login_required
def daily(request):
    cashier = None
    is_owner = request.user.role == "owner"
    if not is_owner:
        cashier = request.user
    elif request.GET.get("cashier_id"):
        from accounts.models import User
        cashier = User.objects.filter(pk=int_or(request.GET["cashier_id"]),
                                      tenant=request.tenant).first()
    day = _parse_day(request.GET.get("date")) or date.today()
    rep = daily_report(request.tenant, day, cashier, include_cost=is_owner)
    return ok(_jsonable(rep))


@api_login_required
def daily_csv(request):
    if request.user.role != "owner":
        return forbidden()
    day = _parse_day(request.GET.get("date")) or date.today()
    rep = daily_report(request.tenant, day)
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = f'attachment; filename="daily-{day}.csv"'
    w = csv.writer(resp)
    w.writerow(["Metric", "Value"])
    for k in ("sales_count", "gross", "discounts", "tax", "net", "refunds", "cash_total"):
        w.writerow([k, rep[k]])
    w.writerow([])
    w.writerow(["Cashier", "Opening", "Expected", "Counted", "Variance"])
    for s in rep["cash_sessions"]:
        w.writerow([s["cashier"], s["opening"], s["expected"], s["counted"], s["variance"]])
    return resp


def _jsonable(obj):
    if isinstance(obj, dict):
        return {k: _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_jsonable(v) for v in obj]
    if hasattr(obj, "quantize"):
        return str(obj)
    if isinstance(obj, date):
        return obj.isoformat()
    return obj