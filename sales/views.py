from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from .models import Sale


@login_required
def pos_screen(request):
    return render(request, "sales/pos.html")


@login_required
def sales_list(request):
    qs = Sale.objects.for_tenant(request.tenant).select_related("cashier")
    if request.user.role == "cashier":
        qs = qs.filter(cashier=request.user)
    return render(request, "sales/sales_list.html", {"sales": qs[:100]})


@login_required
def receipt(request, pk):
    qs = Sale.objects.for_tenant(request.tenant).select_related("cashier", "customer")
    if request.user.role == "cashier":
        qs = qs.filter(cashier=request.user)
    sale = get_object_or_404(qs, pk=pk)
    return render(request, "sales/receipt.html", {
        "sale": sale,
        "items": sale.items.all(),
        "payments": sale.payments.all(),
        "paper": request.GET.get("paper", "80mm"),
    })