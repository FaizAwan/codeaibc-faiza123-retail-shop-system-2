from django.urls import path

from . import views

app_name = "superadmin"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("tenants/", views.tenants, name="tenants"),
    path("tenants/<int:pk>/extend/", views.extend_tenant, name="extend_tenant"),
    path("approvals/", views.approvals, name="approvals"),
    path("payments/<int:pk>/approve/", views.approve_payment, name="approve_payment"),
    path("payments/<int:pk>/reject/", views.reject_payment, name="reject_payment"),
    path("messages/", views.messages_view, name="messages"),
    path("messages/<int:pk>/read/", views.message_toggle_read, name="message_read"),
    path("messages/<int:pk>/delete/", views.message_delete, name="message_delete"),
]