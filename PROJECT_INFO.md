# Informasi Proyek SIFAK

SIFAK (Sistem Informasi Fasilitas dan Keluhan Kampus) adalah aplikasi web berbasis Django untuk pelaporan dan pengelolaan kerusakan fasilitas kampus secara terpusat.

---

## 1. Ringkasan Aplikasi

| Item | Nilai |
|------|-------|
| Nama Aplikasi | SIFAK |
| Kepanjangan | Sistem Informasi Fasilitas dan Keluhan Kampus |
| Framework Utama | Python Django 6.1.4 |
| Bahasa Pemrograman | Python 3.13.5 |
| Database | SQLite |
| Bahasa Antarmuka | Bahasa Indonesia |
| Frontend | HTML5, CSS3, JavaScript Vanilla |
| Template Engine | Django Template Engine |
| Autentikasi | Django Authentication (Custom User Model) |
| Versi Control | Git |

---

## 2. Teknologi dan Library

### Backend
- **Python 3.13.5** — Bahasa pemrograman utama
- **Django 6.1.4** — Framework web utama
- **Django ORM** — Operasi database (tidak menggunakan raw SQL)
- **Django Authentication** — Login, logout, manajemen akun
- **Django Forms** — Validasi input
- **SQLite** — Database lokal

### Frontend
- **HTML5** — Struktur halaman
- **CSS3** — Styling sendiri (responsif, tanpa framework CSS)
- **JavaScript Vanilla** — Interaksi sederhana (toggle sidebar)
- **Django Template Engine** — Renderisasi halaman server-side

### DevOps & Version Control
- **Git** — Version control
- **venv** — Virtual environment (isolasi dependensi)
- **requirements.txt** — Daftar dependensi Python

### Tidak Digunakan (sesuai spesifikasi)
- Tidak ada frontend framework (React, Vue, Angular)
- Tidak ada Docker
- Tidak ada API eksternal
- Tidak ada database server eksternal (MySQL/PostgreSQL)
- Tidak ada library berlebihan
- Tidak ada layanan berbayar
- Tidak ada fitur AI

---

## 3. Struktur Direktori Proyek

```
sifak-django/
├── manage.py
├── requirements.txt
├── README.md
├── PROJECT_INFO.md          (file ini)
├── .gitignore
├── db.sqlite3               (database lokal, tidak diunggah ke Git)
├── config/
│   ├── __init__.py
│   ├── settings.py          (konfigurasi Django, env var)
│   ├── urls.py              (routing URL utama)
│   ├── asgi.py
│   └── wsgi.py
├── accounts/
│   ├── migrations/
│   ├── models.py            (Custom User Model berbasis AbstractUser)
│   ├── forms.py             (LoginForm, MahasiswaRegistrationForm, ProfileForm)
│   ├── views.py             (login, logout, register, profile, admin_users, admin_user_delete)
│   ├── urls.py              (Routing accounts)
│   ├── admin.py             (Admin User)
│   └── tests.py             (Test authentication)
├── reports/
│   ├── migrations/
│   ├── models.py            (Category, Ticket, TicketHistory)
│   ├── forms.py             (TicketForm, TicketStatusForm, CategoryForm)
│   ├── views.py             (dashboard, my_tickets, create_ticket, edit_ticket, delete_ticket,
│   │                         ticket_detail, ticket_update_status, export_csv, all_tickets,
│   │                         admin_categories, admin_category_edit, admin_category_delete,
│   │                         admin_delete_ticket)
│   ├── urls.py              (Routing reports)
│   ├── admin.py             (Admin Category, Ticket, TicketHistory)
│   └── tests.py             (Test tiket, riwayat, admin access)
├── templates/
│   ├── base.html            (Template dasar dengan sidebar untuk halaman terautentikasi)
│   ├── base_auth.html       (Template untuk halaman login/register, tanpa sidebar)
│   ├── accounts/
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── profile.html
│   │   ├── admin_users.html
│   │   └── admin_user_delete.html
│   ├── dashboard/
│   │   └── dashboard.html
│   └── reports/
│       ├── my_tickets.html
│       ├── create_ticket.html
│       ├── edit_ticket.html
│       ├── delete_ticket.html
│       ├── ticket_detail.html
│       ├── ticket_update_status.html
│       ├── all_tickets.html
│       ├── admin_categories.html
│       ├── admin_category_edit.html
│       └── admin_category_delete.html
│       └── admin_delete_ticket.html
├── static/
│   └── css/
│       ├── style.css        (CSS custom responsif)
│       └── auth.css         (CSS untuk halaman login/register)
└── docs/
    ├── PROPOSAL.md
    ├── SYSTEM_DESIGN.md
    ├── TESTING.md
    └── USER_GUIDE.md
```

---

## 4. Tahapan Pengembangan

### FASE 1 — Environment Setup
- Memeriksa Debian WSL (Debian GNU/Linux 13 trixie)
- Memeriksa Python 3.13.5, pip, venv, git
- Membuat direktori `~/projects/sifak-django`
- Membuat virtual environment `.venv`
- Menginstal Django 6.1.4 (kompatibel dengan Python 3.13)
- Menyimpan dependensi ke `requirements.txt`
- Menginisialisasi proyek Django dengan `django-admin startproject config .`
- Membuat aplikasi `accounts` dan `reports`

### FASE 2 — Backend
- Mengonfigurasi `config/settings.py` (database SQLite, custom user model, static files, bahasa Indonesia, environment variables untuk keamanan)
- Membuat **Custom User Model** `accounts.User` berbasis `AbstractUser` dengan field `role` (MAHASISWA/PETUGAS)
- Membuat model database: `Category`, `Ticket`, `TicketHistory`
- Membuat migrations dan menjalankannya (`python manage.py migrate`)
- Membuat Django Forms: `MahasiswaRegistrationForm`, `LoginForm`, `TicketForm`, `TicketStatusForm`, `CategoryForm`, `ProfileForm`
- Membuat views dan URL routing untuk authentication dan tiket
- Mengatur Django Admin untuk manajemen pengguna, kategori, dan tiket

### FASE 3 — Business Logic
- Sistem nomor tiket otomatis: `SIFAK-TAHUN-XXXXX`
- Alur status terkontrol: `BARU → DIVERIFIKASI → DIPROSES → SELESAI`, atau `DITOLAK`
- Pembuatan `TicketHistory` otomatis saat status berubah (old_status ditangkap sebelum form memodifikasi instance)
- Validasi transisi status pada backend (tidak hanya frontend)
- Role-Based Access Control: Mahasiswa, Petugas, Admin
- Dashboard dengan statistik asli dari database (termasuk notifikasi pending/done untuk petugas)
- Pencarian, filter, dan pagination
- Ekspor data laporan ke CSV dengan hak akses sesuai role

### FASE 4 — Frontend
- Template dasar `base.html` dengan sidebar navigasi dan top navigation (untuk halaman terautentikasi)
- Template `base_auth.html` tanpa sidebar (untuk login dan registrasi, tampilan bersih dengan gradient)
- `static/css/auth.css` — styling khusus halaman autentikasi
- Halaman login dan registrasi
- Dashboard dengan statistik cards, notifikasi pending/done, dan distribusi kategori/status
- Tabel laporan dengan badge status dan prioritas
- Halaman detail tiket, form update status, edit tiket, hapus tiket
- Halaman profil pengguna
- Halaman admin: kelola kategori, kelola pengguna, hapus tiket
- Desain responsif untuk layar laptop dan smartphone
- CSS custom tanpa framework eksternal

### FASE 5 — Testing
- Menjalankan `python manage.py check` — tidak ada masalah
- Menjalankan `python manage.py makemigrations --check --dry-run` — tidak ada perubahan
- Menjalankan `python manage.py test` — 24 test lolos
- Memperbaiki bug: `TicketHistory.old_status`, pagination `/all/`, `assigned_to` None pada detail tiket, URL `dashboard` namespace

### FASE 6 — Dokumentasi
- `README.md` — Panduan instalasi dan penggunaan
- `docs/PROPOSAL.md` — Proposal proyek
- `docs/SYSTEM_DESIGN.md` — Desain sistem dengan ERD Mermaid
- `docs/TESTING.md` — Strategi dan hasil pengujian
- `docs/USER_GUIDE.md` — Panduan pengguna
- `PROJECT_INFO.md` — File informasi proyek ini

### FASE 7 — Final Verification
- Server berjalan di `http://127.0.0.1:8000/`
- Semua role memiliki hak akses yang sesuai
- Data tersimpan di SQLite
- Fitur inti berjalan (registrasi, login, buat laporan, edit, hapus, update status, export CSV)
- Kode diunggah ke GitHub: `https://github.com/Bule2365/sifak`

---

## 5. Model Database

### User (Custom User Model)
Diberdasar `AbstractUser` dengan field tambahan:
- `role`: `MAHASISWA` atau `PETUGAS`
- Admin adalah pengguna dengan `is_superuser = True`

### Category
- `id`, `name`, `description`, `is_active`, `created_at`

### Ticket
- `id`, `ticket_number`, `title`, `description`, `category`, `location`, `reporter`, `assigned_to`, `priority`, `status`, `created_at`, `updated_at`
- Prioritas: `RENDAH`, `SEDANG`, `TINGGI` (default: `SEDANG`)
- Status: `BARU`, `DIVERIFIKASI`, `DIPROSES`, `SELESAI`, `DITOLAK` (default: `BARU`)
- Nomor tiket format: `SIFAK-TAHUN-XXXXX`

### TicketHistory
- `id`, `ticket`, `updated_by`, `old_status`, `new_status`, `note`, `created_at`
- Mencatat seluruh riwayat perubahan status dan catatan penanganan

---

## 6. Role dan Hak Akses

| Fitur | Mahasiswa | Petugas | Admin (Superuser) |
|-------|-----------|---------|-------------------|
| Registrasi publik | ✅ | ❌ | ❌ |
| Login | ✅ | ✅ | ✅ |
| Dashboard | ✅ | ✅ | ✅ |
| Notifikasi pending/done | ❌ | ✅ | ✅ |
| Buat laporan | ✅ | ❌ | ❌ |
| Edit laporan sendiri (status BARU) | ✅ | ❌ | ❌ |
| Hapus laporan sendiri (status BARU) | ✅ | ❌ | ❌ |
| Lihat laporan sendiri | ✅ | ❌ | ❌ |
| Edit profil sendiri | ✅ | ✅ | ✅ |
| Lihat semua laporan | ❌ | ✅ | ✅ |
| Ubah status laporan | ❌ | ✅ | ✅ |
| Ubah prioritas | ❌ | ✅ | ✅ |
| Ditugaskan laporan | ❌ | ✅ | ✅ |
| Ekspor CSV (sendiri) | ✅ | ❌ | ❌ |
| Ekspor CSV (semua) | ❌ | ✅ | ✅ |
| Kelola kategori (CRUD) | ❌ | ❌ | ✅ |
| Kelola pengguna (role, hapus) | ❌ | ❌ | ✅ |
| Hapus tiket (admin) | ❌ | ❌ | ✅ |
| Django Admin | ❌ | ❌ | ✅ |

---

## 7. Keamanan

- `SECRET_KEY` diambil dari environment variable `DJANGO_SECRET_KEY`
- `DEBUG` diatur melalui environment variable `DJANGO_DEBUG`
- `ALLOWED_HOSTS` diatur melalui environment variable `DJANGO_ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS` untuk domain production
- Password di-hash menggunakan mekanisme bawaan Django (`set_password`)
- CSRF protection diaktifkan untuk semua form
- Validasi input menggunakan Django Forms
- Role-Based Access Control pada semua halaman
- Pemeriksaan kepemilikan objek sebelum menampilkan detail laporan
- Operasi perubahan data menggunakan POST
- Secure headers untuk production (XSS filter, nosniff, secure cookies)
- Tidak ada secret hardcoded di source code
- Mahasiswa hanya dapat mengedit/hapus tiket miliknya sendiri dengan status BARU
- Petugas tidak dapat mengubah role superuser atau menghapus superuser
- Admin tidak dapat menghapus diri sendiri atau superuser lain

---

## 8. Fitur Utama

1. **Autentikasi**: Login, logout, registrasi publik (hanya mahasiswa), halaman login/register tanpa sidebar dengan tampilan bersih
2. **Manajemen Tiket (Mahasiswa)**: Buat laporan, lihat detail, edit (status BARU), hapus (status BARU), lihat riwayat
3. **Manajemen Tiket (Petugas/Admin)**: Lihat semua laporan, ubah status, ubah prioritas, ditugaskan petugas, hapus tiket (admin)
4. **Riwayat**: TicketHistory mencatat semua perubahan status dengan catatan dan pengguna
5. **Dashboard**: Statistik asli dari database (total, baru, diproses, selesai, ditolak, prioritas tinggi, notifikasi pending/done, distribusi kategori dan status)
6. **Pencarian dan Filter**: Berdasarkan nomor tiket, judul, kategori, status, prioritas, tanggal
7. **Pagination**: Django Paginator bawaan
8. **Export CSV**: Data tiket sesuai hak akses role
9. **Admin CRUD UI**: Kelola kategori (tambah/edit/hapus), kelola pengguna (ubah role/hapus), hapus tiket
10. **Profil Pengguna**: Edit username, nama, email
11. **Antarmuka Responsif**: Sidebar navigasi, cards statistik, badge status, form validasi

---

## 9. Cara Menjalankan Aplikasi

### Pengembangan Lokal (Debian WSL)

```bash
# Masuk ke direktori proyek
cd ~/projects/sifak-django

# Aktifkan virtual environment
source .venv/bin/activate

# Jalankan migrasi database
python manage.py migrate

# Buat akun admin (superuser)
python manage.py createsuperuser

# Jalankan server pengembangan
python manage.py runserver
```

Buka browser: `http://127.0.0.1:8000/`

### Jalankan Pengujian

```bash
source .venv/bin/activate
python manage.py test
```

### Pemeriksaan Keamanan Production

```bash
source .venv/bin/activate
export DJANGO_DEBUG=False
export DJANGO_SECRET_KEY="kunci-rahasia-yang-aman"
export DJANGO_ALLOWED_HOSTS="domain-produksi.com"
python manage.py check --deploy
python manage.py collectstatic --noinput
```

---

## 10. Akun untuk Pengujian

| Username | Role | Password | Catatan |
|----------|------|----------|---------|
| admin | PETUGAS (superuser) | sifak123 | Akses penuh termasuk Django Admin dan admin CRUD UI |
| petugas2 | PETUGAS | sifak123 | Akses halaman petugas, tidak bisa Django Admin |
| mhs2 | MAHASISWA | sifak123 | Akses halaman mahasiswa saja |

Catatan: Semua user di atas menggunakan password yang sama (`sifak123`) untuk keperluan pengujian lokal. Ganti dengan password yang aman untuk production.

---

## 11. Deployment PythonAnywhere

1. Buat akun di [pythonanywhere.com](https://www.pythonanywhere.com/)
2. Buat Bash Console dan clone repository:
   ```bash
   git clone https://github.com/Bule2365/sifak.git
   cd sifak-django
   ```
3. Buat virtual environment:
   ```bash
   mkvirtualenv --python=/usr/bin/python3.13 sifak-venv
   pip install -r requirements.txt
   ```
4. Migrasi dan buat superuser:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. Konfigurasi Web App (Manual Configuration, Python 3.13)
6. Edit WSGI file, atur `DJANGO_DEBUG=False`, `ALLOWED_HOSTS`, `SECRET_KEY`
7. Jalankan `python manage.py collectstatic --noinput`
8. Atur static files mapping: `/static/` → direktori `staticfiles`
9. Klik Reload dan buka aplikasi melalui domain PythonAnywhere

---

## 12. Repository GitHub

URL: `https://github.com/Bule2365/sifak`

Branch: `main`

File tidak diunggah ke Git (terdapat di `.gitignore`):
- `.venv/` — Virtual environment
- `db.sqlite3` — Database SQLite
- `__pycache__/` — Cache Python
- `.env` — File environment variable (jika ada)
- `*.log` — File log

---

## 13. Dokumen Pendukung

- `README.md` — Panduan instalasi dan penggunaan cepat
- `docs/PROPOSAL.md` — Proposal proyek
- `docs/SYSTEM_DESIGN.md` — Desain sistem, ERD, use case
- `docs/TESTING.md` — Strategi dan hasil pengujian
- `docs/USER_GUIDE.md` — Panduan pengguna lengkap
- `PROJECT_INFO.md` — File informasi proyek ini

---

Dibuat sebagai tugas mata kuliah pengembangan perangkat lunak dengan Django di lingkungan Debian WSL.
