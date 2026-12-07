from django.urls import path

from . import views

app_name = "website"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("features/", views.features, name="features"),
    path("services/", views.services, name="services"),
    path("contact/", views.contact, name="contact"),
    path("healthz/", views.healthz, name="healthz"),
]