# System Design - SIFAK

## Arsitektur aplikasi

SIFAK menggunakan arsitektur Django sederhana dengan pemisahan tanggung jawab:

- **config/** - Konfigurasi proyek Django (settings, urls, wsgi, asgi).
- **accounts/** - Aplikasi untuk manajemen pengguna (Custom User Model, authentication, registrasi).
- **reports/** - Aplikasi untuk manajemen laporan (Category, Ticket, TicketHistory, views, forms).
- **templates/** - Template HTML untuk semua halaman.
- **static/css/style.css** - Styling custom untuk antarmuka.

## Struktur database

### User (Custom User Model, AbstractUser)

| Field | Tipe | Keterangan |
|-------|------|------------|
| username | CharField | Nama pengguna |
| first_name | CharField | Nama depan |
| last_name | CharField | Nama belakang |
| email | EmailField | Alamat email |
| password | CharField | Sandi (di-hash Django) |
| role | CharField | MAHASISWA atau PETUGAS |
| is_active | BooleanField | Status aktif |
| date_joined | DateTimeField | Tanggal pendaftaran |

### Category

| Field | Tipe | Keterangan |
|-------|------|------------|
| id | AutoField | Primary key |
| name | CharField | Nama kategori |
| description | TextField | Deskripsi kategori |
| is_active | BooleanField | Status aktif |
| created_at | DateTimeField | Tanggal dibuat |

### Ticket

| Field | Tipe | Keterangan |
|-------|------|------------|
| id | AutoField | Primary key |
| ticket_number | CharField | Nomor tiket (SIFAK-TAHUN-XXXXX) |
| title | CharField | Judul laporan |
| description | TextField | Deskripsi kerusakan |
| category | ForeignKey | Referensi ke Category |
| location | CharField | Lokasi kerusakan |
| reporter | ForeignKey | Pelapor (User) |
| assigned_to | ForeignKey | Petugas penangan (User) |
| priority | CharField | RENDAH, SEDANG, TINGGI |
| status | CharField | BARU, DIVERIFIKASI, DIPROSES, SELESAI, DITOLAK |
| created_at | DateTimeField | Tanggal dibuat |
| updated_at | DateTimeField | Tanggal diupdate |

### TicketHistory

| Field | Tipe | Keterangan |
|-------|------|------------|
| id | AutoField | Primary key |
| ticket | ForeignKey | Referensi ke Ticket |
| updated_by | ForeignKey | User yang melakukan perubahan |
| old_status | CharField | Status lama |
| new_status | CharField | Status baru |
| note | TextField | Catatan penanganan |
| created_at | DateTimeField | Tanggal perubahan |

## ERD (Mermaid)

```mermaid
erDiagram
    User ||--o{ Ticket : "melaporkan (reporter)"
    User ||--o{ Ticket : "ditugaskan (assigned_to)"
    User ||--o{ TicketHistory : "membuat perubahan"
    Category ||--o{ Ticket : "mengkategorikan"
    Ticket ||--o{ TicketHistory : "mempunyai riwayat"

    User {
        string username PK
        string role
        string email
    }

    Category {
        int id PK
        string name
        boolean is_active
    }

    Ticket {
        int id PK
        string ticket_number
        string title
        string status
        string priority
        datetime created_at
    }

    TicketHistory {
        int id PK
        string old_status
        string new_status
        string note
        datetime created_at
    }
```

## Relasi antar-model

- **User → Ticket (reporter)**: Satu user (mahasiswa) dapat memiliki banyak tiket sebagai pelapor. `on_delete=CASCADE`.
- **User → Ticket (assigned_to)**: Satu petugas dapat ditugaskan banyak tiket. `on_delete=SET_NULL`.
- **Category → Ticket**: Satu kategori dapat memiliki banyak tiket. `on_delete=PROTECT`.
- **Ticket → TicketHistory**: Satu tiket dapat memiliki banyak riwayat. `on_delete=CASCADE`.
- **User → TicketHistory**: Satu user dapat membuat banyak riwayat perubahan. `on_delete=SET_NULL`.

## Alur bisnis

### Pembuatan tiket (Mahasiswa)
1. Mahasiswa mengisi form laporan (judul, kategori, lokasi, deskripsi).
2. Sistem membuat tiket dengan status BARU dan prioritas SEDANG.
3. Sistem generate nomor tiket: SIFAK-TAHUN-XXXXX.
4. Sistem membuat TicketHistory awal.

### Perubahan status (Petugas/Admin)
1. Petugas/admin membuka halaman update status.
2. Memilih status baru, prioritas, petugas penangan, dan catatan.
3. Sistem memvalidasi transisi status (Baru→Diverifikasi→Diproses→Selesai, atau Ditolak).
4. Sistem menyimpan perubahan dan membuat TicketHistory.

### Alur status
```
BARU → DIVERIFIKASI → DIPROSES → SELESAI
  ↳ Ditolak (dari BARU atau DIVERIFIKASI)
```

## Diagram use case (Mermaid)

```mermaid
graph TD
    M[Mahasiswa] -->|Registrasi| R[Halaman Registrasi]
    M -->|Login| L[Halaman Login]
    M -->|Dashboard| D[Dashboard Mahasiswa]
    M -->|Buat Laporan| C[Buat Laporan]
    M -->|Lihat Laporan| T[Detail Tiket]
    
    P[Petugas] -->|Login| L
    P -->|Dashboard| DP[Dashboard Petugas]
    P -->|Semua Laporan| A[Semua Laporan]
    P -->|Update Status| U[Update Status]
    
    A[Admin] -->|Login| L
    A -->|Django Admin| ADM[Django Admin]
    A -->|Ekspor CSV| CSV[Ekspor CSV]
```

## Hak akses berdasarkan role

| Fitur | Mahasiswa | Petugas | Admin |
|-------|-----------|---------|-------|
| Registrasi | ✓ | ✗ | ✗ |
| Login | ✓ | ✓ | ✓ |
| Dashboard sendiri | ✓ | ✓ | ✓ |
| Buat laporan | ✓ | ✗ | ✗ |
| Lihat laporan sendiri | ✓ | ✗ | ✗ |
| Lihat semua laporan | ✗ | ✓ | ✓ |
| Ubah status laporan | ✗ | ✓ | ✓ |
| Ubah prioritas | ✗ | ✓ | ✓ |
| Ditugaskan laporan | ✗ | ✓ | ✓ |
| Ekspor CSV | ✓ (sendiri) | ✓ | ✓ |
| Django Admin | ✗ | ✗ | ✓ |
