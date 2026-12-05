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

    def test_petugas_back_button_links_to_all_tickets(self):
        """Tombol Kembali di detail tiket petugas mengarah ke daftar semua laporan."""
        self.login_petugas()
        ticket = Ticket.objects.create(
            title='Test',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        response = self.client.get(reverse('reports:ticket_detail', args=[ticket.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f'href="{reverse("reports:all_tickets")}"')
        self.assertNotContains(response, f'href="{reverse("reports:my_tickets")}"')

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


class TicketHistoryTest(BaseTest):
    """Pengujian khusus untuk model TicketHistory dan pencatatan riwayat status."""

    def setUp(self):
        super().setUp()
        self.login_petugas()
        self.ticket = Ticket.objects.create(
            title='Tiket Uji Riwayat',
            description='desc',
            category=self.cat,
            location='Lokasi',
            reporter=self.mhs,
            status=Ticket.STATUS_BARU,
        )
        self.url = reverse('reports:ticket_update_status', args=[self.ticket.pk])

    def test_history_old_status_baru_ke_diverifikasi(self):
        """Test A: BARU -> DIVERIFIKASI, old_status = BARU, new_status = DIVERIFIKASI."""
        response = self.client.post(self.url, {
            'status': Ticket.STATUS_DIVERIFIKASI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Divalidasi oleh petugas.',
        })
        self.assertEqual(response.status_code, 302)

        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.STATUS_DIVERIFIKASI)

        history = TicketHistory.objects.filter(ticket=self.ticket).latest('created_at')
        self.assertEqual(history.old_status, Ticket.STATUS_BARU)
        self.assertEqual(history.new_status, Ticket.STATUS_DIVERIFIKASI)
        self.assertEqual(history.note, 'Divalidasi oleh petugas.')
        self.assertEqual(history.updated_by, self.petugas)

    def test_history_diverifikasi_ke_diproses(self):
        """Test B: DIVERIFIKASI -> DIPROSES, old_status = DIVERIFIKASI, new_status = DIPROSES."""
        # Pertama ubah ke DIVERIFIKASI
        self.client.post(self.url, {
            'status': Ticket.STATUS_DIVERIFIKASI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Divalidasi.',
        })
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.STATUS_DIVERIFIKASI)

        # Kemudian ubah ke DIPROSES
        response = self.client.post(self.url, {
            'status': Ticket.STATUS_DIPROSES,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Sedang diproses.',
        })
        self.assertEqual(response.status_code, 302)

        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.STATUS_DIPROSES)

        history = TicketHistory.objects.filter(ticket=self.ticket).latest('created_at')
        self.assertEqual(history.old_status, Ticket.STATUS_DIVERIFIKASI)
        self.assertEqual(history.new_status, Ticket.STATUS_DIPROSES)
        self.assertEqual(history.note, 'Sedang diproses.')
        self.assertEqual(history.updated_by, self.petugas)

    def test_history_diproses_ke_selesai(self):
        """Test C: DIPROSES -> SELESAI, old_status = DIPROSES, new_status = SELESAI."""
        # Ubah ke DIVERIFIKASI lalu DIPROSES
        self.client.post(self.url, {
            'status': Ticket.STATUS_DIVERIFIKASI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Divalidasi.',
        })
        self.client.post(self.url, {
            'status': Ticket.STATUS_DIPROSES,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Sedang diproses.',
        })
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.STATUS_DIPROSES)

        # Kemudian ubah ke SELESAI
        response = self.client.post(self.url, {
            'status': Ticket.STATUS_SELESAI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Selesai diperbaiki.',
        })
        self.assertEqual(response.status_code, 302)

        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.STATUS_SELESAI)

        history = TicketHistory.objects.filter(ticket=self.ticket).latest('created_at')
        self.assertEqual(history.old_status, Ticket.STATUS_DIPROSES)
        self.assertEqual(history.new_status, Ticket.STATUS_SELESAI)
        self.assertEqual(history.note, 'Selesai diperbaiki.')
        self.assertEqual(history.updated_by, self.petugas)

    def test_history_transaksi_ilegal_tidak_membuat_riwayat(self):
        """Test D: Transisi ilegal tidak mengubah database dan tidak membuat riwayat baru."""
        history_count_sebelum = TicketHistory.objects.filter(ticket=self.ticket).count()

        response = self.client.post(self.url, {
            'status': Ticket.STATUS_SELESAI,  # Tidak bisa langsung dari BARU ke SELESAI
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Coba transisi ilegal.',
        })
        self.assertEqual(response.status_code, 200)

        # Database tidak berubah
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.STATUS_BARU)

        # Tidak ada riwayat baru
        history_count_setelah = TicketHistory.objects.filter(ticket=self.ticket).count()
        self.assertEqual(history_count_sebelum, history_count_setelah)

    def test_history_catatan_dan_pengguna_tersimpan(self):
        """Test E: Catatan penanganan dan pengguna yang melakukan perubahan tersimpan."""
        response = self.client.post(self.url, {
            'status': Ticket.STATUS_DIVERIFIKASI,
            'priority': Ticket.PRIORITY_HIGH,
            'assigned_to': self.petugas.pk,
            'note': 'Catatan penanganan spesifik.',
        })
        self.assertEqual(response.status_code, 302)

        history = TicketHistory.objects.filter(ticket=self.ticket).latest('created_at')
        self.assertEqual(history.note, 'Catatan penanganan spesifik.')
        self.assertEqual(history.updated_by, self.petugas)
        self.assertIsNotNone(history.created_at)


class AdminAccessTest(BaseTest):
    """Pengujian akses Django Admin berdasarkan role."""

    def test_superuser_can_access_admin(self):
        """Superuser dapat mengakses Django Admin."""
        self.login_admin()
        url = '/admin/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_petugas_biasa_tidak_can_access_admin(self):
        """Petugas biasa (bukan superuser) tidak dapat mengakses Django Admin."""
        self.login_petugas()
        url = '/admin/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

    def test_mahasiswa_tidak_can_access_admin(self):
        """Mahasiswa tidak dapat mengakses Django Admin."""
        self.login_mhs()
        url = '/admin/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

    def test_registrasi_publik_hanya_mahasiswa(self):
        """Registrasi publik hanya menghasilkan akun dengan role MAHASISWA."""
        url = reverse('accounts:register')
        data = {
            'username': 'regmhs',
            'first_name': 'Reg',
            'last_name': 'Mhs',
            'email': 'regmhs@kampus.ac.id',
            'password1': 'TestPass123',
            'password2': 'TestPass123',
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)
        user = User.objects.get(username='regmhs')
        self.assertEqual(user.role, User.ROLE_MAHASISWA)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.is_staff)
