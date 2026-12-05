from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


class AuthenticationTest(TestCase):
    def test_register_mahasiswa_success(self):
        url = reverse('accounts:register')
        data = {
            'username': 'mahasiswa1',
            'first_name': 'Budi',
            'last_name': 'Santoso',
            'email': 'budi@kampus.ac.id',
            'password1': 'TestPass123',
            'password2': 'TestPass123',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='mahasiswa1')
        self.assertEqual(user.role, User.ROLE_MAHASISWA)
        self.assertTrue(user.check_password('TestPass123'))

    def test_register_email_duplicate(self):
        User.objects.create_user(
            username='existing', email='existing@kampus.ac.id',
            password='pass123', role=User.ROLE_MAHASISWA
        )
        url = reverse('accounts:register')
        data = {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'existing@kampus.ac.id',
            'password1': 'TestPass123',
            'password2': 'TestPass123',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 200)
        self.assertIn('Email sudah terdaftar.', response.context['form'].errors['email'])

    def test_login_success(self):
        User.objects.create_user(
            username='mahasiswa1', email='m1@kampus.ac.id',
            password='TestPass123', role=User.ROLE_MAHASISWA
        )
        url = reverse('accounts:login')
        response = self.client.post(url, {
            'username': 'mahasiswa1',
            'password': 'TestPass123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.client.session.get('_auth_user_id'))

    def test_login_invalid_password(self):
        User.objects.create_user(
            username='mahasiswa1', email='m1@kampus.ac.id',
            password='TestPass123', role=User.ROLE_MAHASISWA
        )
        url = reverse('accounts:login')
        response = self.client.post(url, {
            'username': 'mahasiswa1',
            'password': 'WrongPassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('Username atau kata sandi salah.', response.context['form'].non_field_errors())

    def test_logout(self):
        user = User.objects.create_user(
            username='mahasiswa1', email='m1@kampus.ac.id',
            password='TestPass123', role=User.ROLE_MAHASISWA
        )
        self.client.login(username='mahasiswa1', password='TestPass123')
        url = reverse('accounts:logout')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
