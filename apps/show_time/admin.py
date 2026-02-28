from django.contrib import admin

from base.base_admin import BaseAdmin
from apps.show_time.models import ShowTime


@admin.register(ShowTime)
class ShowTimeAdmin(BaseAdmin):
    list_display = ('cinema', 'movie', 'date', 'empty_seats', 'expired')
    list_filter = ('expired',)

    readonly_fields = ('description','expired') + BaseAdmin.readonly_fields
