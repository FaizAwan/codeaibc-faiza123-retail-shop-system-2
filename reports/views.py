from datetime import date

from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils.dateparse import parse_date

from core.permissions import roles_required

from .services import daily_report


@login_required
@roles_required("owner")
def owner_dashboard(request):
    return render(request, "reports/dashboard.html")


@login_required
def daily_report_page(request):
    day = parse_date(request.GET.get("date", "")) or date.today()
    is_owner = request.user.role == "owner"
    cashier = None if is_owner else request.user
    rep = daily_report(request.tenant, day, cashier, include_cost=is_owner)
    return render(request, "reports/daily_report.html", {
        "rep": rep, "day": day, "is_owner": is_owner})


@login_required
def cash_page(request):
    if request.user.role == "super_admin":
        return redirect("superadmin:dashboard")
    return render(request, "reports/cash.html")