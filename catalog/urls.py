from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("products/", views.products_page, name="products"),
    path("customers/", views.customers_page, name="customers"),
]