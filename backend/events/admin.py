from django.contrib import admin
from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        'event_code',
        'name',
        'category',
        'venue',
        'event_date',
        'ticket_price',
        'total_seats',
        'available_seats',
        'created_by',
    )

    list_filter = ('category', 'event_date')

    search_fields = (
        'event_code',
        'name',
        'venue',
    )

    readonly_fields = ('created_at', 'updated_at')

    ordering = ('event_date',)