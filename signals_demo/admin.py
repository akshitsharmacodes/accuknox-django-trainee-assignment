from django.contrib import admin

from .models import AuditLog, Order

admin.site.register(Order)
admin.site.register(AuditLog)
