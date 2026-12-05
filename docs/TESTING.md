# Testing - SIFAK

## Strategi testing

Pengujian dilakukan menggunakan Django TestCase untuk unit test dan integration test. Pengujian mencakup authentication, authorization, ticket management, dashboard, search/filter/pagination, dan CSV export.

## Skenario pengujian

### Authentication
1. Registrasi berhasil - pengguna baru dapat mendaftar sebagai mahasiswa.
2. Registrasi dengan email duplikat ditolak.
3. Login berhasil dengan kredensial yang benar.
4. Login dengan kata sandi salah ditolak.
5. Logout berhasil.

### Authorization
1. Mahasiswa tidak dapat melihat tiket milik mahasiswa lain (403 Forbidden).
2. Mahasiswa tidak dapat mengubah status tiket.
3. Petugas dapat mengakses halaman semua laporan.
4. Mahasiswa tidak dapat mengakses halaman petugas (403 Forbidden).
5. Admin dapat mengakses seluruh fitur administratif.

### Ticket
1. Pembuatan tiket berhasil dengan nomor tiket otomatis.
2. Nomor tiket dibuat dengan format SIFAK-TAHUN-XXXXXX.
3. Validasi form berjalan (field wajib diisi).
4. Status berubah dengan benar sesuai alur transisi.
5. Status ilegal ditolak oleh server.
6. Riwayat perubahan tersimpan dalam TicketHistory.

### Dashboard dan laporan
1. Statistik dihitung dari database asli (tidak hardcode).
2. Pencarian berdasarkan nomor tiket dan judul berfungsi.
3. Filter berdasarkan kategori, status, prioritas, dan tanggal berfungsi.
4. Pagination bawaan Django berfungsi.
5. CSV export berfungsi dengan data yang sesuai hak akses.
6. CSV export mahasiswa tidak membocorkan data pengguna lain.

## Hasil pengujian aktual

```
Ran 24 tests
OK
```

Semua 24 test case berhasil lolos tanpa error atau failure.

### Detail test case

| Test Case | Status |
|-----------|--------|
| test_register_mahasiswa_success | PASS |
| test_register_email_duplicate | PASS |
| test_login_success | PASS |
| test_login_invalid_password | PASS |
| test_logout | PASS |
| test_create_ticket_success | PASS |
| test_mahasiswa_cannot_see_other_ticket | PASS |
| test_petugas_can_access_all_tickets | PASS |
| test_mahasiswa_cannot_access_petugas_page | PASS |
| test_status_transition_valid | PASS |
| test_status_transition_invalid | PASS |
| test_status_note_required | PASS |
| test_csv_export_mahasiswa_only_own | PASS |
| test_csv_export_petugas_all | PASS |
| test_dashboard_stats_from_db | PASS |
| test_history_old_status_baru_ke_diverifikasi | PASS |
| test_history_diverifikasi_ke_diproses | PASS |
| test_history_diproses_ke_selesai | PASS |
| test_history_transaksi_ilegal_tidak_membuat_riwayat | PASS |
| test_history_catatan_dan_pengguna_tersimpan | PASS |
| test_superuser_can_access_admin | PASS |
| test_petugas_biasa_tidak_can_access_admin | PASS |
| test_mahasiswa_tidak_can_access_admin | PASS |
| test_registrasi_publik_hanya_mahasiswa | PASS |

## Daftar bug yang ditemukan dan penyelesaiannya

| Bug | Penyebab | Penyelesaian |
|-----|----------|--------------|
| `NoReverseMatch: Reverse for 'dashboard'` | URL name 'dashboard' tidak ditemukan karena `app_name = 'reports'` | Mengganti semua `url 'dashboard'` menjadi `url 'reports:dashboard'` dan `redirect('dashboard')` menjadi `redirect('reports:dashboard')` |
| `assertFormError` gagal | Django 6.1 merespons sebagai `HttpResponse` bukan `TemplateResponse` | Mengganti `assertFormError` dengan pengecekan `response.context['form'].errors` |
| `old_status` bernilai baru setelah `form.is_valid()` | Django 6.1 `ModelForm.full_clean()` memanggil `construct_instance()` yang memperbarui instance selama validasi | Pindahkan pembuatan `TicketHistory` dari `TicketStatusForm.save()` ke view, capture `old_status` sebelum `form.is_valid()`, gunakan `transaction.atomic()` |
| `IntegrityError: NOT NULL constraint failed: reporter_id` | Ticket model memerlukan reporter saat dibuat | Pastikan reporter selalu diisi saat create tiket |
| Tiket tidak muncul di `/all/` | Template menggunakan `tickets.object_list` (list) bukan `page_obj.object_list` (Page object) | Ganti semua referensi `tickets.*` dengan `page_obj.*`, fix akses `assigned_to` yang bisa `None` |

## Cara menjalankan pengujian

```bash
cd ~/projects/sifak-django
source .venv/bin/activate
python manage.py test
```

## Periksa konfigurasi

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py check --deploy
```

## Konfigurasi Production

Sebelum deployment ke production (PythonAnywhere), pastikan:

1. Set environment variable `DJANGO_SECRET_KEY` dengan nilai baru (jangan gunakan nilai development).
2. Set `DJANGO_DEBUG=False`.
3. Set `DJANGO_ALLOWED_HOSTS` dengan domain production.
4. Jalankan `python manage.py collectstatic --noinput`.
5. Jalankan `python manage.py check --deploy` untuk verifikasi keamanan.


