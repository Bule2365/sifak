from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
import io
import csv

User = get_user_model()

from reports.models import Category, Ticket, TicketHistory


class BaseTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            'admin', 'admin@kampus.ac.id', 'admin123',
            first_name='Admin', last_name='Sistem', role=User.ROLE_PETUGAS
        )
        self.petugas = User.objects.create_user(
            'petugas1', 'petugas@kampus.ac.id', 'petugas123',
            first_name='Petugas', last_name='Satu', role=User.ROLE_PETUGAS
        )
        self.mhs = User.objects.create_user(
            'mhs1', 'mhs1@kampus.ac.id', 'mhs123',
            first_name='Mahasiswa', last_name='Satu', role=User.ROLE_MAHASISWA
        )
        self.mhs2 = User.objects.create_user(
            'mhs2', 'mhs2@kampus.ac.id', 'mhs123',
            first_name='Mahasiswa', last_name='Dua', role=User.ROLE_MAHASISWA
        )
        self.cat = Category.objects.create(name='Elektronik', description='Peralatan elektronik')

    def login_mhs(self):
        self.client.login(username='mhs1', password='mhs123')

    def login_petugas(self):
        self.client.login(username='petugas1', password='petugas123')

    def login_admin(self):
        self.client.login(username='admin', password='admin123')


class TicketTest(BaseTest):
    def test_create_ticket_success(self):
        self.login_mhs()
        url = reverse('reports:create_ticket')
        data = {
            'title': 'AC rusak',
            'category': self.cat.pk,
            'location': 'Gedung A Lt 2',
            'description': 'AC tidak dingin.',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        ticket = Ticket.objects.get(title='AC rusak')
        self.assertTrue(ticket.ticket_number.startswith('SIFAK-'))
        self.assertEqual(ticket.reporter, self.mhs)
        self.assertEqual(ticket.status, Ticket.STATUS_BARU)
        self.assertEqual(ticket.priority, Ticket.PRIORITY_MEDIUM)
        # History created
        self.assertTrue(TicketHistory.objects.filter(ticket=ticket).exists())

    def test_mahasiswa_cannot_see_other_ticket(self):
        self.login_mhs()
        ticket = Ticket.objects.create(
            ticket_number='SIFAK-2026-00001', title='Tiket Lain',
            description='desc', category=self.cat, location='Lokasi',
            reporter=self.mhs2, status=Ticket.STATUS_BARU,
        )
        url = reverse('reports:ticket_detail', args=[ticket.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    def test_petugas_can_access_all_tickets(self):
        self.login_petugas()
        url = reverse('reports:all_tickets')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_mahasiswa_cannot_access_petugas_page(self):
        self.login_mhs()
        url = reverse('reports:all_tickets')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 403)

    def test_status_transition_valid(self):
        self.login_petugas()
        ticket = Ticket.objects.create(
            title='Test',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        url = reverse('reports:ticket_update_status', args=[ticket.pk])
        response = self.client.post(url, {
            'status': Ticket.STATUS_DIVERIFIKASI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Divalidasi.',
        })
        self.assertEqual(response.status_code, 302)
        ticket.refresh_from_db()
        self.assertEqual(ticket.status, Ticket.STATUS_DIVERIFIKASI)
        self.assertTrue(TicketHistory.objects.filter(ticket=ticket, new_status=Ticket.STATUS_DIVERIFIKASI).exists())

    def test_status_transition_invalid(self):
        self.login_petugas()
        ticket = Ticket.objects.create(
            title='Test',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        url = reverse('reports:ticket_update_status', args=[ticket.pk])
        response = self.client.post(url, {
            'status': Ticket.STATUS_SELESAI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Ubah.',
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn(
            'Perubahan status dari BARU ke SELESAI tidak diizinkan.',
            response.context['form'].errors['status']
        )

    def test_status_note_required(self):
        self.login_petugas()
        ticket = Ticket.objects.create(
            title='Test',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        url = reverse('reports:ticket_update_status', args=[ticket.pk])
        response = self.client.post(url, {
            'status': Ticket.STATUS_DIVERIFIKASI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('kosong', response.context['form'].errors['note'][0].lower())

    def test_csv_export_mahasiswa_only_own(self):
        self.login_mhs()
        Ticket.objects.create(
            title='Tiket A',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        Ticket.objects.create(
            title='Tiket B',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs2,
            status=Ticket.STATUS_BARU,
        )
        url = reverse('reports:export_csv')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        reader = csv.reader(io.StringIO(content))
        rows = list(reader)
        self.assertEqual(len(rows), 2)
        self.assertIn('Tiket A', content)
        self.assertNotIn('Tiket B', content)

    def test_csv_export_petugas_all(self):
        self.login_petugas()
        Ticket.objects.create(
            title='Tiket A',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        Ticket.objects.create(
            title='Tiket B',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs2,
            status=Ticket.STATUS_BARU,
        )
        url = reverse('reports:export_csv')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        self.assertIn('Tiket A', content)
        self.assertIn('Tiket B', content)

    def test_dashboard_stats_from_db(self):
        self.login_mhs()
        Ticket.objects.create(
            title='T1',
            description='d',
            category=self.cat,
            location='L',
            reporter=self.mhs,
            status=Ticket.STATUS_SELESAI,
        )
        Ticket.objects.create(
            title='T2',
            description='d',
            category=self.cat,
            location='L',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        url = reverse('reports:dashboard')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['stats']['total'], 2)
        self.assertEqual(response.context['stats']['selesai'], 1)
        self.assertEqual(response.context['stats']['baru'], 1)
