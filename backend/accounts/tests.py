
from django.contrib.auth.models import User

from rest_framework.test import APITestCase, APIClient
from rest_framework import status

from .models import UserProfile


class AccountAPITests(APITestCase):

    def setUp(self):
        self.client = APIClient()

        self.register_url = '/api/auth/register/'
        self.login_url = '/api/auth/login/'
        self.profile_url = '/api/auth/profile/'

        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test@12345',
            'phone_number': '9876543210'
        }

    def test_user_registration_successfully(self):
        response = self.client.post(
            self.register_url, self.user_data, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='testuser').exists())
        self.assertTrue(
            UserProfile.objects.filter(
                user__username='testuser',
                role='customer'
            ).exists()
        )

    def test_registration_returns_jwt_tokens(self):
        response = self.client.post(
            self.register_url, self.user_data, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_duplicate_username_registration_rejected(self):
        User.objects.create_user(
            username='testuser',
            email='existing@example.com',
            password='Test@12345'
        )

        response = self.client.post(
            self.register_url, self.user_data, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_email_registration_rejected(self):
        User.objects.create_user(
            username='existinguser',
            email='test@example.com',
            password='Test@12345'
        )

        response = self.client.post(
            self.register_url, self.user_data, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_public_registration_cannot_assign_admin_role(self):
        data = self.user_data.copy()
        data['role'] = 'admin'

        response = self.client.post(
            self.register_url, data, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        user = User.objects.get(username='testuser')
        self.assertEqual(user.profile.role, 'customer')
        self.assertFalse(user.is_staff)

    def test_user_login_successfully(self):
        User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='Test@12345'
        )

        response = self.client.post(
            self.login_url,
            {
                'username': 'testuser',
                'password': 'Test@12345'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_with_invalid_password_rejected(self):
        User.objects.create_user(
            username='testuser',
            password='Test@12345'
        )

        response = self.client.post(
            self.login_url,
            {
                'username': 'testuser',
                'password': 'WrongPassword'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_with_nonexistent_user_rejected(self):
        response = self.client.post(
            self.login_url,
            {
                'username': 'unknownuser',
                'password': 'Test@12345'
            },
            format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_view_profile(self):
        user = User.objects.create_user(
            username='testuser',
            password='Test@12345'
        )

        # Create the profile required by ProfileView.
        UserProfile.objects.create(
            user=user,
            role='customer'
        )

        self.client.force_authenticate(user=user)

        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user']['username'], 'testuser')

    def test_unauthenticated_user_cannot_view_profile(self):
        response = self.client.get(self.profile_url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
