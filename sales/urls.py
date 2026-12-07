from django.urls import path

from . import views

app_name = "sales"

urlpatterns = [
    path("pos/", views.pos_screen, name="pos"),
    path("sales/", views.sales_list, name="sales_list"),
    path("sales/<int:pk>/receipt/", views.receipt, name="receipt"),
]