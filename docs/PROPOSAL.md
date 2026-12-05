# Proposal - SIFAK

## Judul Proyek

SIFAK - Sistem Informasi Fasilitas dan Keluhan Kampus

## Latar belakang

Pengelolaan kerusakan fasilitas kampus (seperti AC rusak, lampu mati, kursi rusak, toilet bocor, dan sebagainya) saat ini masih dilakukan secara tidak terstruktur. Mahasiswa melaporkan kerusakan melalui pesan pribadi, komunikasi lisan ke petugas, atau pencatatan manual di kantor pengelola. Akibatnya:

- Laporan sulit dilacak dan memantau perkembangannya.
- Tidak ada transparansi mengenai status perbaikan.
- Petugas kesulitan mengelola prioritas dan penugasan laporan.
- Admin tidak memiliki data statistik untuk evaluasi fasilitas.

## Identifikasi masalah

1. Tidak ada sistem terpusat untuk pelaporan kerusakan fasilitas kampus.
2. Laporan kerusakan sering hilang atau tidak tercatat dengan baik.
3. Tidak ada transparansi status perbaikan bagi pelapor.
4. Kesulitan menganalisis pola kerusakan fasilitas yang sering terjadi.
5. Tidak ada riwayat penanganan yang tersimpan secara terstruktur.

## Rumusan masalah

1. Bagaimana membangun sistem pelaporan kerusakan fasilitas kampus yang terpusat dan dapat diakses oleh mahasiswa?
2. Bagaimana mengelola alur status laporan dari pembuatan sampai selesai dengan baik?
3. Bagaimana menyediakan statistik dan data untuk evaluasi fasilitas kampus?
4. Bagaimana memastikan hanya petugas dan admin yang dapat mengubah status laporan?

## Tujuan

1. Membuat sistem pelaporan kerusakan fasilitas kampus yang terpusat berbasis web.
2. Menerapkan alur status laporan yang terkontrol dan tercatat.
3. Menyediakan dashboard statistik untuk evaluasi fasilitas kampus.
4. Menerapkan hak akses berdasarkan peran (mahasiswa, petugas, admin).

## Manfaat

1. Mahasiswa dapat melaporkan kerusakan dengan mudah dan memantau statusnya.
2. Petugas dapat mengelola laporan dan menindaklanjuti secara terstruktur.
3. Admin dapat memantau seluruh laporan dan mengevaluasi fasilitas.
4. Data statistik tersedia untuk pengambilan keputusan pemeliharaan fasilitas.

## Batasan masalah

1. Aplikasi hanya dapat diakses dalam jaringan lokal (localhost).
2. Database menggunakan SQLite (tidak menggunakan database server eksternal).
3. Tidak menggunakan frontend framework (React, Vue, Angular).
4. Tidak menggunakan API eksternal.
5. Bahasa antarmuka menggunakan Bahasa Indonesia.

## Target pengguna

1. Mahasiswa - sebagai pelapor kerusakan fasilitas.
2. Petugas - sebagai penangan laporan kerusakan.
3. Admin - sebagai pengelola sistem dan data.

## Kebutuhan fungsional

1. Registrasi akun mahasiswa (publik).
2. Login dan logout untuk semua role.
3. Pembuatan laporan kerusakan oleh mahasiswa.
4. Melihat daftar laporan milik sendiri (mahasiswa).
5. Melihat semua laporan (petugas dan admin).
6. Mengubah status dan prioritas laporan (petugas dan admin).
7. Menambahkan catatan penanganan (petugas dan admin).
8. Melihat riwayat perubahan status.
9. Dashboard dengan statistik dari database.
10. Pencarian, filter, dan pagination.
11. Ekspor data laporan ke CSV.
12. Pengelolaan kategori dan pengguna melalui Django Admin.

## Kebutuhan nonfungsional

1. Antarmuka responsif (laptop dan smartphone).
2. Keamanan dengan Django Authentication dan CSRF protection.
3. Role-Based Access Control.
4. Validasi input menggunakan Django Forms.
5. Semua perubahan status dicatat dalam riwayat.

## Gambaran solusi

Aplikasi web berbasis Django dengan tiga peran pengguna: Mahasiswa, Petugas, dan Admin. Mahasiswa dapat membuat laporan dan melihat statusnya. Petugas dapat mengelola semua laporan dan mengubah status. Admin memiliki akses penuh melalui Django Admin dan dashboard admin. Data disimpan di SQLite.

## Metode pengembangan

Pengembangan dilakukan secara bertahap dengan pendekatan yang sederhana, menggunakan Django sebagai framework utama, SQLite sebagai database, dan CSS/JavaScript Vanilla untuk frontend.
