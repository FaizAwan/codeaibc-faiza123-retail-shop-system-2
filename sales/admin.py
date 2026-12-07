from django.contrib import admin

from .models import CashMovement, CashSession, Payment, Sale, SaleItem

admin.site.register(CashSession)
admin.site.register(CashMovement)
admin.site.register(Sale)
admin.site.register(SaleItem)
admin.site.register(Payment)