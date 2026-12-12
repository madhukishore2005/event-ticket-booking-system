
from django.urls import path

from .views import (
    BookEventView,
    MyBookingsView,
    CancelBookingView,
    AddSeatsView,
)

urlpatterns = [
    path(
        'events/<int:event_id>/book/',
        BookEventView.as_view(),
        name='book-event'
    ),
    path(
        'bookings/me/',
        MyBookingsView.as_view(),
        name='my-bookings'
    ),
    path(
        'bookings/<int:booking_id>/cancel/',
        CancelBookingView.as_view(),
        name='cancel-booking'
    ),
    path(
        'events/<int:event_id>/add-seats/',
        AddSeatsView.as_view(),
        name='add-seats'
    ),
]
