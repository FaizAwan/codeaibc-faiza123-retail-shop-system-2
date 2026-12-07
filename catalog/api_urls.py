from django.urls import path

from . import api

urlpatterns = [
    path("products/", api.products_list, name="api_products"),
    path("products/create/", api.product_create, name="api_product_create"),
    path("products/barcode/<str:code>/", api.product_by_barcode, name="api_product_barcode"),
    path("products/<int:pk>/update/", api.product_update, name="api_product_update"),
    path("products/<int:pk>/delete/", api.product_delete, name="api_product_delete"),
    path("customers/", api.customers_list, name="api_customers"),
    path("customers/create/", api.customer_create, name="api_customer_create"),
    path("customers/<int:pk>/update/", api.customer_update, name="api_customer_update"),
]