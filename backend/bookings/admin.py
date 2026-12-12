from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'event',
        'tickets',
        'price_at_booking',
        'total_price',
        'booked_at',
        'status',
    )

    list_filter = ('status', 'booked_at')

    search_fields = (
        'user__username',
        'event__name',
        'event__event_code',
    )

    readonly_fields = (
        'booked_at',
        'price_at_booking',
        'total_price',
    )

    ordering = ('-booked_at',)