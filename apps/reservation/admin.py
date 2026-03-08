from django.contrib import admin

from apps.reservation.models import Reservation
from base.base_admin import BaseAdmin


@admin.register(Reservation)
class ReservationAdmin(BaseAdmin):
    list_display = ('user', 'show_time','code','status')
    list_filter = ('status',)
    readonly_fields = ('code','price','is_vip','description') + BaseAdmin.readonly_fields
