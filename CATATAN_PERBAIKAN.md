# Catatan Perbaikan DIRI+

## Perubahan

1. `apps/dashboard/tests.py`
   - Fixture siswa menggunakan `consent_version` aktif dari `SiteSetting`.
   - Pengujian hak akses, pencabutan berbagi jurnal, dan penghapusan akun kini benar-benar menjalankan view yang diuji, bukan berhenti pada redirect persetujuan ulang.
   - Tes ringkasan Guru BK juga memeriksa hasil agregasi mingguan.

2. `apps/dashboard/views.py`
   - Ringkasan mingguan jurnal dibentuk menggunakan tanggal lokal di Python, bukan fungsi pemotongan tanggal SQL yang dapat bergantung pada tabel zona waktu MySQL.
   - Filter privasi tetap membatasi ringkasan hanya pada jurnal yang dibagikan aktif oleh siswa dari kelas Guru BK terkait.

## Validasi

- `python manage.py check`: lulus.
- `python manage.py test`: 25 tes lulus.
- Pengujian dilakukan dengan database SQLite sementara di lingkungan validasi. Database proyek dan `.env` lokal tidak diubah.

## File lokal yang tidak disertakan

Arsip ini tidak menyertakan `.env`, folder `venv`, cache Python, atau database lokal. Pertahankan `.env` dan `venv` yang sudah ada di komputer Anda.
