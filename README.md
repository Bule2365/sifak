# SIFAK - Sistem Informasi Fasilitas dan Keluhan Kampus

## Deskripsi

SIFAK (Sistem Informasi Fasilitas dan Keluhan Kampus) adalah aplikasi web berbasis Django untuk pelaporan dan pengelolaan kerusakan fasilitas kampus secara terpusat. Sistem ini memungkinkan mahasiswa melaporkan kerusakan fasilitas, petugas menangani laporan, dan admin memantau serta mengevaluasi fasilitas kampus.

## Latar belakang

Pengelolaan kerusakan fasilitas kampus sering dilakukan melalui pesan pribadi, komunikasi lisan, atau pencatatan manual. Hal ini menyebabkan laporan sulit dilacak, perkembangan perbaikan kurang transparan, dan pihak pengelola kesulitan menganalisis kerusakan yang sering terjadi.

## Tujuan

1. Mempermudah mahasiswa dalam melaporkan kerusakan fasilitas.
2. Mempermudah petugas dalam mengelola laporan dan melakukan tindak lanjut.
3. Membantu admin memantau seluruh laporan.
4. Menyediakan data statistik untuk evaluasi fasilitas kampus.
5. Menyimpan riwayat aktivitas dan perubahan status laporan.

## Teknologi yang digunakan

- Python 3.13.5
- Django 6.1.4
- SQLite (database lokal)
- HTML5, CSS3, JavaScript Vanilla
- Django Template Engine
- Django Authentication
- Django Forms

## Fitur

- Registrasi dan login dengan Custom User Model (role: Mahasiswa, Petugas)
- Role-Based Access Control (Mahasiswa, Petugas, Admin)
- Pembuatan laporan kerusakan fasilitas oleh mahasiswa
- Manajemen status tiket dengan alur yang terkontrol (Baru → Diverifikasi → Diproses → Selesai, atau Ditolak)
- Riwayat perubahan status (TicketHistory)
- Dashboard dengan statistik dari data database asli
- Pencarian, filter, dan pagination
- Ekspor data laporan ke CSV
- Django Admin untuk pengelolaan kategori, pengguna, dan tiket
- Antarmuka responsif dengan sidebar navigasi

## Struktur direktori

```
sifak-django/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── db.sqlite3
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── accounts/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
├── reports/
│   ├── migrations/
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── tests.py
├── templates/
│   ├── base.html
│   ├── accounts/
│   ├── dashboard/
│   └── reports/
├── static/
│   └── css/
│       └── style.css
└── docs/
    ├── PROPOSAL.md
    ├── SYSTEM_DESIGN.md
    ├── TESTING.md
    └── USER_GUIDE.md
```

*Catatan: `db.sqlite3` dan `.venv/` tidak diunggah ke GitHub (terdaftar di `.gitignore`).*

## Persyaratan sistem

- Python 3.10 atau lebih baru
- pip dan venv
- Git

## Instalasi

```bash
# Clone atau pindah ke direktori proyek
cd ~/projects/sifak-django

# Buat virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Instal dependensi
pip install -r requirements.txt

# Jalankan migrasi database
python manage.py migrate

# Buat akun admin (superuser)
python manage.py createsuperuser

# Jalankan server
python manage.py runserver
```

Buka browser: `http://127.0.0.1:8000/`

## Cara membuat akun admin

```bash
source .venv/bin/activate
python manage.py createsuperuser
```

Ikuti prompt untuk memasukkan username, email, dan password.

## Cara menjalankan pengujian

```bash
source .venv/bin/activate
python manage.py test
```

## Cara backup dan restore SQLite

**Backup:**
```bash
cp db.sqlite3 db.sqlite3.backup
```

**Restore:**
```bash
cp db.sqlite3.backup db.sqlite3
```

## Catatan keamanan

- Password di-hash menggunakan mekanisme bawaan Django.
- CSRF protection diaktifkan untuk semua form.
- Role-Based Access Control diterapkan pada semua halaman.
- `SECRET_KEY` diambil dari environment variable `DJANGO_SECRET_KEY` (tidak ditulis langsung di source code).
- `DEBUG` diatur melalui environment variable `DJANGO_DEBUG` (harus `False` pada produksi).
- `ALLOWED_HOSTS` diatur melalui environment variable `DJANGO_ALLOWED_HOSTS`.
- Static files dikumpulkan dengan `python manage.py collectstatic --noinput` sebelum deployment.

## Konfigurasi Production (Environment Variables)

Buat file `.env` (tidak diunggah ke Git) atau atur environment variable pada server:

```
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost,username.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://username.pythonanywhere.com
```
