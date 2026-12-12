
from decimal import Decimal

from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAdminUser

from events.models import Event
from .models import Booking


class BookEventView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, event_id):
        tickets = request.data.get('tickets')

        if (
            isinstance(tickets, bool)
            or not isinstance(tickets, int)
            or tickets < 1
        ):
            return Response(
                {'error': 'Tickets must be a whole number greater than zero.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            event = get_object_or_404(
                Event.objects.select_for_update(),
                id=event_id
            )

            if event.event_date <= timezone.now():
                return Response(
                    {'error': 'Cannot book tickets for past events.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if tickets > event.available_seats:
                return Response(
                    {'error': 'Not enough seats available.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            price = event.ticket_price
            total_price = price * tickets

            event.available_seats -= tickets
            event.save(update_fields=['available_seats'])

            booking = Booking.objects.create(
                user=request.user,
                event=event,
                tickets=tickets,
                price_at_booking=price,
                total_price=total_price,
                status='confirmed'
            )

        return Response({
            'message': 'Booking successful.',
            'id': booking.id,
            'event': event.name,
            'tickets': booking.tickets,
            'price_at_booking': str(booking.price_at_booking),
            'total_price': str(booking.total_price),
            'booked_at': booking.booked_at,
            'status': booking.status
        }, status=status.HTTP_201_CREATED)


class MyBookingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        bookings = Booking.objects.filter(
            user=request.user
        ).select_related('event').order_by('-booked_at')

        data = []

        for booking in bookings:
            data.append({
                'id': booking.id,
                'event': booking.event.name,
                'event_code': booking.event.event_code,
                'tickets': booking.tickets,
                'price_at_booking': str(booking.price_at_booking),
                'total_price': str(booking.total_price),
                'booked_at': booking.booked_at,
                'status': booking.status
            })

        return Response(data, status=status.HTTP_200_OK)


class CancelBookingView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, booking_id):
        with transaction.atomic():
            booking = get_object_or_404(
                Booking.objects.select_for_update().select_related('event'),
                id=booking_id
            )

            if booking.user_id != request.user.id:
                return Response(
                    {'error': 'You cannot cancel another user booking.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            if booking.status == 'cancelled':
                return Response(
                    {'error': 'This booking has already been cancelled.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            event = Event.objects.select_for_update().get(
                id=booking.event_id
            )

            if event.event_date <= timezone.now():
                return Response(
                    {'error': 'Cannot cancel after the event has started.'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            event.available_seats = F('available_seats') + booking.tickets
            event.save(update_fields=['available_seats'])
            event.refresh_from_db()

            booking.status = 'cancelled'
            booking.save(update_fields=['status'])

        return Response(
            {'message': 'Booking cancelled successfully.'},
            status=status.HTTP_200_OK
        )


class AddSeatsView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request, event_id):
        seats = request.data.get('seats')

        if (
            isinstance(seats, bool)
            or not isinstance(seats, int)
            or seats < 1
        ):
            return Response(
                {'error': 'Seats must be a whole number greater than zero.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():
            event = get_object_or_404(
                Event.objects.select_for_update(),
                id=event_id
            )

            event.total_seats += seats
            event.available_seats += seats

            event.save(
                update_fields=['total_seats', 'available_seats']
            )

        return Response({
            'message': 'Seats added successfully.',
            'total_seats': event.total_seats,
            'available_seats': event.available_seats
        }, status=status.HTTP_200_OK)
