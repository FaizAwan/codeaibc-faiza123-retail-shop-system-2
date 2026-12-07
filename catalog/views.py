from django.contrib.auth.decorators import login_required
from django.shortcuts import render


@login_required
def products_page(request):
    return render(request, "catalog/products.html", {"can_edit": request.user.role == "owner"})


@login_required
def customers_page(request):
    return render(request, "catalog/customers.html")