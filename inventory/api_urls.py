from django.urls import path

from . import api

urlpatterns = [
    path("stock/movements/", api.movements_list, name="api_movements"),
    path("stock/in/", api.stock_in, name="api_stock_in"),
    path("stock/adjust/", api.stock_adjust, name="api_stock_adjust"),
]