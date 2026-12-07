from django.urls import path

from . import api

urlpatterns = [
    path("dashboard/", api.dashboard, name="api_dashboard"),
    path("reports/daily/", api.daily, name="api_daily"),
    path("reports/daily.csv", api.daily_csv, name="api_daily_csv"),
]