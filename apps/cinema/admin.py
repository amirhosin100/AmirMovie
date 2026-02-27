from django.contrib import admin

from apps.cinema.models import Cinema
from base.base_admin import BaseAdmin


@admin.register(Cinema)
class CinemaAdmin(BaseAdmin):
    list_display = ('title',)
    search_fields = ('title',)
