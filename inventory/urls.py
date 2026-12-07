from django.urls import path
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

app_name = "inventory"


@login_required
def stock_page(request):
    return render(request, "inventory/stock.html", {"is_owner": request.user.role == "owner"})


urlpatterns = [
    path("stock/", stock_page, name="stock"),
]