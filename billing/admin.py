from django.contrib import admin

from .models import Plan, Subscription, SubscriptionPayment

admin.site.register(Plan)
admin.site.register(Subscription)
admin.site.register(SubscriptionPayment)