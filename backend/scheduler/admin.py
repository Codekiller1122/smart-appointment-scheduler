from django.contrib import admin
from .models import Provider, Availability, Appointment

@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    list_display = ('id','name','phone','email')

@admin.register(Availability)
class AvailabilityAdmin(admin.ModelAdmin):
    list_display = ('id','provider','weekday','start_time','end_time')

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('id','provider','customer_name','customer_phone','start_at','status')
