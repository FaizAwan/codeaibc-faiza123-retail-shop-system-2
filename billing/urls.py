from django.urls import path

from . import views

app_name = "billing"

urlpatterns = [
    path("renew/", views.renew, name="renew"),
    path("bank-proof/", views.submit_bank_proof, name="bank_proof"),
    path("history/", views.history, name="history"),
    path("invoice/<int:pk>/", views.invoice, name="invoice"),
    path("proof/<int:pk>/", views.proof_download, name="proof"),
    path("callback/<str:method>/", views.gateway_callback, name="callback"),
]