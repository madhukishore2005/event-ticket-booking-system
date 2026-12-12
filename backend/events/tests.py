
from datetime import timedelta
from decimal import Decimal

from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from .models import Event


class EventModelTests(TestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='eventadmin',
            email='admin@example.com',
            password='Test@12345'
        )

        self.event_data = {
            'event_code': 'EVT001',
            'name': 'Python Conference',
            'venue': 'Hyderabad Convention Centre',
            'category': 'Technology',
            'event_date': timezone.now() + timedelta(days=30),
            'ticket_price': Decimal('499.00'),
            'total_seats': 100,
            'available_seats': 100,
            'created_by': self.admin
        }

    def test_create_event_successfully(self):
        event = Event.objects.create(**self.event_data)

        self.assertEqual(event.name, 'Python Conference')
        self.assertEqual(event.event_code, 'EVT001')
        self.assertEqual(event.available_seats, 100)

    def test_event_code_must_be_unique(self):
        Event.objects.create(**self.event_data)

        duplicate_data = self.event_data.copy()
        duplicate_data['name'] = 'Another Conference'

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Event.objects.create(**duplicate_data)

    def test_available_seats_cannot_exceed_total_seats(self):
        event = Event(**self.event_data)
        event.available_seats = 150

        with self.assertRaises(ValidationError):
            event.full_clean()

    def test_available_seats_cannot_be_negative(self):
        event = Event(**self.event_data)
        event.available_seats = -1

        with self.assertRaises(ValidationError):
            event.full_clean()


class EventAPITests(APITestCase):

    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='apiadmin',
            email='apiadmin@example.com',
            password='Test@12345'
        )

        self.customer = User.objects.create_user(
            username='customer01',
            email='customer@example.com',
            password='Test@12345'
        )

        self.client = APIClient()

        self.event_data = {
            'event_code': 'API001',
            'name': 'Django Developer Conference',
            'venue': 'Hyderabad',
            'category': 'Technology',
            'event_date': (
                timezone.now() + timedelta(days=20)
            ).isoformat(),
            'ticket_price': '599.00',
            'total_seats': 100,
            'available_seats': 100
        }

        self.event = Event.objects.create(
            event_code='API002',
            name='Python Workshop',
            venue='Bangalore',
            category='Technology',
            event_date=timezone.now() + timedelta(days=25),
            ticket_price=Decimal('399.00'),
            total_seats=50,
            available_seats=50,
            created_by=self.admin
        )

    def test_admin_can_create_event(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.post(
            '/api/events/',
            self.event_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Event.objects.filter(event_code='API001').exists()
        )

    def test_customer_cannot_create_event(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.post(
            '/api/events/',
            self.event_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_unauthenticated_user_cannot_create_event(self):
        response = self.client.post(
            '/api/events/',
            self.event_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_public_can_view_events(self):
        response = self.client.get('/api/events/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_public_listing_excludes_past_events(self):
        past_event = Event.objects.create(
            event_code='PAST001',
            name='Past Conference',
            venue='Hyderabad',
            category='Technology',
            event_date=timezone.now() - timedelta(days=2),
            ticket_price=Decimal('299.00'),
            total_seats=50,
            available_seats=50,
            created_by=self.admin
        )

        response = self.client.get('/api/events/')

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        event_codes = [
            event['event_code'] for event in response.data
        ]

        self.assertNotIn(past_event.event_code, event_codes)
        self.assertIn(self.event.event_code, event_codes)

    def test_event_search_by_name(self):
        response = self.client.get(
            '/api/events/search/',
            {'search': 'Python'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, 'Python Workshop')

    def test_event_search_with_no_results(self):
        response = self.client.get(
            '/api/events/search/',
            {'search': 'NonExistingEvent'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, [])

    def test_event_search_by_date_range(self):
        start_date = (
            timezone.localdate() + timedelta(days=20)
        ).isoformat()

        end_date = (
            timezone.localdate() + timedelta(days=30)
        ).isoformat()

        response = self.client.get(
            '/api/events/search/',
            {
                'start_date': start_date,
                'end_date': end_date
            }
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['event_code'], 'API002')

    def test_event_search_by_minimum_price(self):
        response = self.client.get(
            '/api/events/search/',
            {'min_price': '400'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_event_search_by_maximum_price(self):
        response = self.client.get(
            '/api/events/search/',
            {'max_price': '400'}
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['event_code'], 'API002')

    def test_admin_can_update_event(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.put(
            f'/api/events/{self.event.id}/',
            {
                **self.event_data,
                'event_code': 'API002',
                'name': 'Updated Python Workshop'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_customer_cannot_update_event(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.put(
            f'/api/events/{self.event.id}/',
            {
                **self.event_data,
                'event_code': 'API002',
                'name': 'Unauthorized Update'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_delete_event(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.delete(
            f'/api/events/{self.event.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Event.objects.filter(id=self.event.id).exists()
        )

    def test_customer_cannot_delete_event(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.delete(
            f'/api/events/{self.event.id}/'
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(
            Event.objects.filter(id=self.event.id).exists()
        )

    def test_invalid_event_data_is_rejected(self):
        self.client.force_authenticate(user=self.admin)

        invalid_data = self.event_data.copy()
        invalid_data['total_seats'] = 0

        response = self.client.post(
            '/api/events/',
            invalid_data,
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
