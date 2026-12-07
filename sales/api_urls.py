from django.urls import path

from . import api

urlpatterns = [
    path("pos/session/", api.session_status, name="api_session"),
    path("pos/session/open/", api.session_open, name="api_session_open"),
    path("pos/session/movement/", api.session_movement, name="api_session_movement"),
    path("pos/session/close/", api.session_close, name="api_session_close"),
    path("sales/create/", api.sale_create, name="api_sale_create"),
    path("sales/<int:pk>/", api.sale_detail, name="api_sale_detail"),
    path("sales/<int:pk>/void/", api.sale_void, name="api_sale_void"),
]