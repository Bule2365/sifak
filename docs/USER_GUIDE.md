# Panduan Pengguna - SIFAK

## Cara registrasi

1. Buka browser dan akses `http://127.0.0.1:8000/`.
2. Klik "Daftar sebagai mahasiswa" pada halaman login.
3. Isi username, nama depan, nama belakang, email, kata sandi, dan konfirmasi kata sandi.
4. Klik "Daftar".
5. Akun mahasiswa akan dibuat dan Anda dapat langsung login.

Catatan: Registrasi publik hanya membuat akun dengan peran Mahasiswa. Petugas dan Admin dibuat oleh admin melalui Django Admin.

## Cara login

1. Akses `http://127.0.0.1:8000/accounts/login/`.
2. Masukkan username dan kata sandi.
3. Klik "Masuk".
4. Anda akan diarahkan ke dashboard sesuai peran Anda.

## Cara membuat laporan (Mahasiswa)

1. Login sebagai mahasiswa.
2. Klik "Buat Laporan" pada sidebar.
3. Isi formulir:
   - Judul Laporan
   - Kategori Kerusakan
   - Lokasi Kerusakan
   - Deskripsi Kerusakan
4. Klik "Kirim Laporan".
5. Sistem akan memberikan nomor tiket (contoh: SIFAK-2026-00001).
6. Anda akan diarahkan ke halaman detail tiket.

## Cara memantau laporan (Mahasiswa)

1. Login sebagai mahasiswa.
2. Klik "Laporan Saya" pada sidebar.
3. Anda akan melihat daftar laporan yang Anda buat.
4. Klik nomor tiket untuk melihat detail lengkap dan riwayat penanganan.
5. Anda dapat menggunakan pencarian dan filter untuk menyaring laporan.

## Cara menangani laporan (Petugas)

1. Login sebagai petugas.
2. Klik "Semua Laporan" pada sidebar.
3. Pilih laporan yang ingin ditangani.
4. Klik "Perbarui Status" pada halaman detail tiket.
5. Pilih status baru, prioritas, petugas penangan, dan tambahkan catatan penanganan.
6. Klik "Simpan Perubahan".
7. Riwayat perubahan akan tersimpan dan dapat dilihat pada halaman detail tiket.

Alur status yang diizinkan:
- BARU → DIVERIFIKASI → DIPROSES → SELESAI
- BARU → DITOLAK
- DIVERIFIKASI → DITOLAK

Status SELESAI dan DITOLAK adalah status akhir (tidak dapat diubah lagi).

## Cara mengelola sistem (Admin)

1. Login sebagai admin (superuser).
2. Akses `http://127.0.0.1:8000/admin/` untuk Django Admin.
3. Kelola kategori laporan (tambah, edit, nonaktifkan).
4. Kelola akun pengguna (ubah role, aktifkan/nonaktifkan).
5. Kelola tiket (lihat semua, ubah status, assigned_to).
6. Lihat dashboard admin untuk statistik keseluruhan.
7. Ekspor data laporan ke CSV dari halaman "Semua Laporan".

## Cara mengekspor data

1. Login sebagai mahasiswa, petugas, atau admin.
2. Akses halaman laporan yang sesuai.
3. Klik tombol "Ekspor CSV".
4. File CSV akan diunduh dengan nama `laporan_sifak.csv`.
5. Mahasiswa hanya dapat mengekspor laporan miliknya sendiri.
6. Petugas dan admin dapat mengekspor semua laporan.

## URL lokal

- Beranda/Login: `http://127.0.0.1:8000/`
- Registrasi: `http://127.0.0.1:8000/accounts/register/`
- Logout: `http://127.0.0.1:8000/accounts/logout/`
- Dashboard: `http://127.0.0.1:8000/`
- Laporan Saya: `http://127.0.0.1:8000/tickets/`
- Buat Laporan: `http://127.0.0.1:8000/tickets/create/`
- Semua Laporan: `http://127.0.0.1:8000/all/`
- Django Admin: `http://127.0.0.1:8000/admin/`
