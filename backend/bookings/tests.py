
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from events.models import Event
from .models import Booking


class BookingAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='bookingadmin',
            email='bookingadmin@example.com',
            password='Test@12345'
        )

        self.customer = User.objects.create_user(
            username='bookuser01',
            email='bookuser01@example.com',
            password='Test@12345'
        )

        self.other_customer = User.objects.create_user(
            username='bookuser02',
            email='bookuser02@example.com',
            password='Test@12345'
        )

        self.client = APIClient()

        self.event = Event.objects.create(
            event_code='BOOK001',
            name='Python Conference',
            venue='Hyderabad',
            category='Technology',
            event_date=timezone.now() + timedelta(days=30),
            ticket_price=Decimal('500.00'),
            total_seats=100,
            available_seats=100,
            created_by=self.admin
        )

    def test_customer_can_book_tickets(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED
        )

    def test_booking_reduces_available_seats(self):
        self.client.force_authenticate(user=self.customer)

        self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 3},
            format='json'
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 97)

    def test_unauthenticated_user_cannot_book(self):
        response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED
        )

    def test_booking_more_seats_than_available_is_rejected(self):
        self.event.available_seats = 2
        self.event.save()

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 3},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_zero_ticket_booking_is_rejected(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 0},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_negative_ticket_booking_is_rejected(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': -2},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_customer_can_view_own_bookings(self):
        self.client.force_authenticate(user=self.customer)

        self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        response = self.client.get('/api/bookings/me/')

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_customer_can_cancel_booking(self):
        self.client.force_authenticate(user=self.customer)

        booking_response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        booking_id = booking_response.data.get('id')

        response = self.client.post(
            f'/api/bookings/{booking_id}/cancel/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

    def test_cancellation_restores_available_seats(self):
        self.client.force_authenticate(user=self.customer)

        booking_response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 4},
            format='json'
        )

        booking_id = booking_response.data.get('id')

        self.client.post(
            f'/api/bookings/{booking_id}/cancel/'
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)

    def test_customer_cannot_cancel_another_users_booking(self):
        self.client.force_authenticate(user=self.customer)

        booking_response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        booking_id = booking_response.data.get('id')

        self.client.force_authenticate(user=self.other_customer)

        response = self.client.post(
            f'/api/bookings/{booking_id}/cancel/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )

    def test_admin_can_add_seats_to_event(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            f'/api/events/{self.event.id}/add-seats/',
            {'seats': 20},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.total_seats, 120)
        self.assertEqual(self.event.available_seats, 120)

    def test_cannot_book_past_event(self):
        self.event.event_date = timezone.now() - timedelta(days=1)
        self.event.save()

        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_booking_cannot_be_cancelled_twice(self):
        self.client.force_authenticate(user=self.customer)

        booking_response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        booking_id = booking_response.data.get('id')

        first_response = self.client.post(
            f'/api/bookings/{booking_id}/cancel/'
        )

        second_response = self.client.post(
            f'/api/bookings/{booking_id}/cancel/'
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

    def test_cannot_cancel_after_event_starts(self):
        self.client.force_authenticate(user=self.customer)

        booking_response = self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        booking_id = booking_response.data.get('id')

        # Reload the event to avoid overwriting the updated seat count.
        self.event.refresh_from_db()

        self.event.event_date = timezone.now() - timedelta(minutes=1)
        self.event.save()

        response = self.client.post(
            f'/api/bookings/{booking_id}/cancel/'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 98)

    def test_booking_price_remains_unchanged_after_event_price_update(self):
        self.client.force_authenticate(user=self.customer)

        self.client.post(
            f'/api/events/{self.event.id}/book/',
            {'tickets': 2},
            format='json'
        )

        self.event.ticket_price = Decimal('700.00')
        self.event.save()

        booking = Booking.objects.get(
            user=self.customer,
            event=self.event
        )

        self.assertEqual(
            booking.price_at_booking,
            Decimal('500.00')
        )

        self.assertEqual(
            booking.total_price,
            Decimal('1000.00')
        )

    def test_customer_cannot_add_seats_to_event(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            f'/api/events/{self.event.id}/add-seats/',
            {'seats': 20},
            format='json'
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN
        )
