from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("", views.owner_dashboard, name="owner_dashboard"),
    path("daily-report/", views.daily_report_page, name="daily_report"),
    path("cash/", views.cash_page, name="cash"),
]