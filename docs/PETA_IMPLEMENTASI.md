# Peta implementasi DIRI+ terhadap PRD v2.1

Dokumen kebutuhan yang berlaku: [`PRD_DIRI_Plus_v2.1_Implementasi.md`](PRD_DIRI_Plus_v2.1_Implementasi.md). Prompt kerja aktif: [`Prompt_Pengerjaan_DIRI_Plus_v2.1_Lanjutan.md`](Prompt_Pengerjaan_DIRI_Plus_v2.1_Lanjutan.md).

| Kebutuhan PRD | Lokasi utama | Status audit paket saat ini |
|---|---|---|
| Akun, autentikasi, penyediaan akun Admin, persetujuan pertama | `apps/accounts/`, `apps/school/`, `templates/accounts/` | Implementasi tersedia; uji manual tetap diperlukan |
| Kelas dan profil siswa | `apps/school/`, `apps/dashboard/` | Implementasi tersedia |
| Peran, pemilik, dan pembatasan akses | `apps/accounts/rbac.py`, `apps/dashboard/views.py`, `apps/feedback/views.py` | Implementasi tersedia; cakupan tes diperluas bertahap |
| Konten emosi dan relasi strategi | `apps/emotions/`, `apps/reflection/` | Implementasi tersedia; tes publik ditambahkan pada Tahap 7 |
| Kartu situasi dan relasi emosi | `apps/situations/`, `static/js/situations.js` | Implementasi tersedia; tes publik ditambahkan pada Tahap 7 |
| Jeda dan refleksi browser | `apps/reflection/views.py`, `templates/reflection/`, `static/js/reflection.js` | Implementasi tersedia; tes privasi browser ditambahkan pada Tahap 7 |
| Catatan terenkripsi dan permintaan bantuan | `apps/reflection/models.py`, `apps/reflection/forms.py` | Implementasi tersedia; uji HeidiSQL manual tetap wajib |
| Dashboard siswa, Guru BK, dan Admin | `apps/dashboard/`, `templates/siswa/`, `templates/guru/`, `templates/admin_panel/` | Layout dan view tersedia; matriks CRUD/RBAC harus dilengkapi |
| Pengaturan, audit, statistik anonim, halaman bantuan | `apps/core/` | Implementasi tersedia; tes agregasi/privasi ditambahkan bertahap |
| SUS dan observasi tugas | `apps/feedback/` | Model, form, view tersedia; suite tes Tahap 7 ditambahkan |
| Retensi dan backup | `apps/dashboard/management/commands/purge_expired.py`, `scripts/` | Implementasi tersedia; uji restore dan retensi manual belum dibuktikan |

## Status Tahap 7

- [x] Modul feedback/SUS/observasi sudah ada; tidak dibuat ulang.
- [x] Suite `apps/feedback/tests.py` tidak lagi placeholder.
- [x] Tes publik emosi, kartu situasi, dan refleksi ditambahkan.
- [x] Checklist manual, audit privasi, dan lembar observasi tersedia di `docs/TAHAP_7_CHECKLIST_UJI_DAN_UMPAN_BALIK.md`.
- [x] Pengguna melaporkan `python manage.py check` bersih dan `python manage.py test` lulus 70/70 pada iterasi pertama Tahap 7.
- [ ] Empat tes matriks RBAC tambahan pada iterasi berikutnya dijalankan dan hasilnya dicatat (belum terkonfirmasi).
- [ ] Matriks CRUD/RBAC lengkap untuk semua entitas dan aktor.
- [ ] Audit DevTools/HeidiSQL.
- [ ] Uji SUS dan lima tugas setelah izin sekolah/wali tersedia.

**Catatan:** pengguna memilih melanjutkan ke Tahap 8 tanpa menunggu seluruh pemeriksaan Tahap 7. Karena itu Tahap 7 berstatus *ditunda sebagian*, bukan dinyatakan selesai. Hasil 70/70 adalah bukti tes otomatis yang benar-benar dilaporkan lulus; bukan bukti audit manual atau seluruh matriks CRUD.


## Status Tahap 8 — Hardening dan Persiapan Rilis

- [x] Audit awal `settings.py`, middleware keamanan, `.env.example`, skrip backup/restore, aset statis, README, dan panduan deployment.
- [x] Penguatan validasi `DEBUG=False`, `ALLOWED_HOSTS`, konfigurasi CSRF trusted origins, opsi HSTS, dan Referrer-Policy.
- [x] Perbaikan pembacaan `BACKUP_ENCRYPTION_KEY` dari `.env`/environment Windows dan pemeriksaan bahwa kunci berbeda dari `FIELD_ENCRYPTION_KEY`.
- [x] Backup file ditulis atomik setelah enkripsi sukses.
- [ ] `python manage.py check --deploy` dijalankan pada konfigurasi staging HTTPS.
- [ ] `collectstatic` dan uji manifest WhiteNoise pada `DEBUG=False`.
- [ ] Backup dan restore diuji pada database sementara terpisah.
- [ ] Lighthouse Accessibility ≥ 90, keyboard, kontras, target sentuh ≥44px, dan viewport 360px diuji.
- [ ] Ukuran payload halaman dan waktu muat diukur pada browser.
- [ ] CSP diperketat setelah inline script/style dipindahkan atau diberi nonce/hash; CSP saat ini masih mengizinkan `unsafe-inline`.

Lihat [`TAHAP_8_AUDIT_HARDENING.md`](TAHAP_8_AUDIT_HARDENING.md) untuk prosedur, batas audit, dan checklist lengkap. **Tahap 8 belum selesai dan proyek belum dinyatakan siap produksi.**


## Persiapan Railway

- [x] Dockerfile produksi, `.dockerignore`, dan `railway.json` disiapkan.
- [x] Variabel MySQL Railway, hostname publik, CSRF, dan private networking didokumentasikan.
- [x] Endpoint health check `/healthz/` memeriksa database secara generik.
- [x] Skrip backup/restore mendukung environment variables Railway dan MariaDB client binary.
- [ ] Build image, `collectstatic`, `check --deploy`, dan migration diuji di Railway staging.
- [ ] Backup/restore diuji pada database staging terpisah dan volume persisten.
- [ ] CSP diperketat; middleware masih mengizinkan `unsafe-inline`.
- [ ] Lighthouse, WCAG 2.1 AA, performa, dan audit privasi manual dibuktikan.

Panduan operasional: [`RAILWAY_DEPLOYMENT.md`](RAILWAY_DEPLOYMENT.md). Catatan pemeriksaan: [`TAHAP_8_RAILWAY_READINESS_ITERASI_1.md`](TAHAP_8_RAILWAY_READINESS_ITERASI_1.md).
