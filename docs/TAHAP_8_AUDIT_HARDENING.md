# Tahap 8 — Audit Hardening dan Persiapan Rilis DIRI+

Tanggal audit kode: 1 Desember 2026  
Acuan: PRD DIRI+ v2.1 dan Prompt Pengerjaan Lanjutan v2.1.

Dokumen ini membedakan **temuan dari pemeriksaan source code**, **perubahan yang sudah diterapkan**, dan **pemeriksaan yang masih memerlukan lingkungan Laragon/browser/server**. Tidak ada klaim bahwa aplikasi sudah siap produksi.

## 1. Ringkasan status

| Area | Temuan source code | Status |
|---|---|---|
| `DEBUG=False` dan SECRET_KEY | Validasi SECRET_KEY kuat sudah ada; validasi `ALLOWED_HOSTS` eksplisit ditambahkan | Diperkuat di kode; perlu cek runtime |
| HTTPS dan cookie | Redirect HTTPS dan cookie Secure diaktifkan saat `DEBUG=False` | Konfigurasi tersedia; belum diuji di HTTPS staging |
| HSTS | HSTS 1 tahun tersedia; subdomain/preload kini dapat diatur eksplisit dan default False | Diperkuat; perlu keputusan domain |
| CSRF | Middleware CSRF aktif; `CSRF_TRUSTED_ORIGINS` kini dibaca dari `.env` | Konfigurasi tersedia; perlu domain staging |
| X-Frame/Referrer/Permissions | Header X-Frame-Options, Referrer-Policy, Permissions-Policy tersedia | Pemeriksaan browser belum dilakukan |
| CSP | CSP tersedia, tetapi masih mengizinkan `unsafe-inline` untuk script/style karena ada inline script dan style di template | Belum memenuhi CSP ketat; refactor inline asset perlu dilakukan |
| Password/login | Validator password, PBKDF2, django-axes, dan session timeout tersedia | Perlu uji runtime dan lockout |
| Static assets | 13 file statis, seluruhnya lokal; total folder static sekitar 492 KB | Tidak ada CDN yang ditemukan; ukuran payload halaman utama belum diukur |
| Backup/restore | Script Fernet tersedia; pembacaan backup key dari `.env`/environment dan pemisahan kunci diperbaiki | Sintaks diperiksa; backup/restore riil belum dicoba |
| Retensi | `purge_expired` tersedia | Perlu diuji pada database uji |
| Aksesibilitas | Struktur responsif dan CSS tersedia | Lighthouse, keyboard, kontras, dan target sentuh belum diuji |
| Deployment | Panduan VPS tersedia | Belum ada domain/sertifikat/server staging untuk validasi |

## 2. Perubahan pada iterasi ini

### 2.1 Penguatan konfigurasi produksi

- `DEBUG=False` sekarang menolak `SECRET_KEY` contoh/terlalu pendek.
- `DEBUG=False` sekarang menolak `ALLOWED_HOSTS` kosong atau wildcard `*`.
- `CSRF_TRUSTED_ORIGINS` dibaca dari `.env`.
- `SECURE_HSTS_INCLUDE_SUBDOMAINS` dan `SECURE_HSTS_PRELOAD` menjadi pengaturan eksplisit dengan default `False`. Aktifkan hanya setelah seluruh subdomain benar-benar HTTPS.
- `SECURE_REFERRER_POLICY` dapat dikonfigurasi dan default tetap `same-origin`.
- Cookie Secure tetap wajib ketika `DEBUG=False`.

### 2.2 Perbaikan alur kunci backup

Sebelumnya backup/restore hanya membaca `BACKUP_ENCRYPTION_KEY` dari environment process. Ini berisiko membingungkan karena `.env` dibaca terpisah untuk kredensial MySQL. Sekarang kedua script memakai `python-decouple`: environment Windows/Task Scheduler diprioritaskan, lalu nilai pada `.env`.

Kedua script menolak kunci backup yang kosong atau sama dengan `FIELD_ENCRYPTION_KEY`. Backup ditulis melalui file `.part` dan dipindahkan atomik ke nama final setelah proses enkripsi berhasil. Nama file memakai timestamp mikrodetik untuk menghindari benturan backup dalam detik yang sama.

**Penting:** perubahan ini tidak menguji kompatibilitas terhadap backup nyata. Jangan mencoba restore ke database operasional. Uji restore hanya ke database MySQL sementara yang terpisah.

## 3. Langkah validasi di Windows/Laragon

Jalankan dari root proyek dan virtual environment aktif:

```powershell
python --version
python manage.py check
python manage.py check --deploy
python manage.py test
python manage.py collectstatic --noinput
```

`check --deploy` harus dijalankan dengan konfigurasi staging/produksi (`DEBUG=False`, `SECRET_KEY` acak yang panjang, `ALLOWED_HOSTS` sesuai host uji, dan konfigurasi HTTPS yang benar). Jangan mengubah konfigurasi lokal Laragon yang masih `DEBUG=True` hanya untuk menghilangkan warning; jangan mengakses situs lokal melalui HTTP setelah mengaktifkan secure redirect tanpa memahami konsekuensinya.

`collectstatic` untuk konfigurasi produksi harus dijalankan di environment yang menggunakan `DEBUG=False`, lalu periksa `STATIC_ROOT` dan manifest WhiteNoise. Jalankan tes halaman dengan server staging yang benar-benar memakai HTTPS.

## 4. Checklist backup dan restore

- [ ] Buat `BACKUP_ENCRYPTION_KEY` baru dengan `Fernet.generate_key()`.
- [ ] Pastikan nilainya berbeda dari `FIELD_ENCRYPTION_KEY`.
- [ ] Simpan di `.env` (tidak di Git) atau environment variable akun Windows untuk Task Scheduler.
- [ ] Jalankan backup ke direktori di luar folder proyek.
- [ ] Pastikan hasil berakhiran `.sql.fernet` dan bukan file SQL plaintext.
- [ ] Buat database uji kosong yang terpisah dari database utama.
- [ ] Uji restore hanya ke database uji dengan `--confirm`.
- [ ] Verifikasi tabel dan record pada database uji setelah restore.
- [ ] Simpan kedua kunci enkripsi di tempat aman yang terpisah dari backup.
- [ ] Pastikan rotasi hanya menghapus file backup lama di direktori output yang dipilih.
- [ ] Dokumentasikan siapa yang berwenang menjalankan restore.

## 5. Checklist aksesibilitas dan UI

- [ ] Uji lebar 360 px, 390 px, tablet, dan desktop.
- [ ] Seluruh fungsi dapat digunakan dengan keyboard saja.
- [ ] Fokus keyboard terlihat dan urutan fokus logis.
- [ ] Label form terhubung ke input; pesan error dapat dibaca screen reader.
- [ ] Semua gambar informatif memiliki alt text; gambar dekoratif memiliki alt kosong.
- [ ] Kontras teks normal minimal sesuai WCAG 2.1 AA.
- [ ] Target sentuh minimal 44 × 44 CSS px.
- [ ] `prefers-reduced-motion` dihormati.
- [ ] Tidak ada horizontal overflow pada lebar 360 px.
- [ ] Lighthouse Accessibility minimal 90 pada build produksi.

## 6. Checklist performa

- [x] Aset Bootstrap dan JavaScript diperiksa berada di `static/` lokal; tidak ditemukan CDN/font eksternal pada template.
- [ ] Ukur transfer size halaman awal pada browser (HTML + CSS/JS yang benar-benar dimuat); target halaman ringan di bawah 500 KB sesuai PRD.
- [ ] Ukur waktu muat pada profil jaringan uji yang disepakati; target beranda ≤ 3 detik.
- [ ] Catat versi browser, ukuran viewport, profil jaringan, dan hasil Lighthouse.
- [ ] Optimalkan gambar menjadi WebP bila ada gambar raster besar.

Catatan: ukuran seluruh folder `static/` yang terlihat pada snapshot ini sekitar 492 KB, tetapi angka itu **bukan** ukuran payload halaman awal. Pengukuran browser masih wajib.

## 7. Checklist keamanan aplikasi

- [ ] Jalankan `python manage.py check --deploy` pada staging HTTPS dan tinjau setiap warning.
- [ ] Pastikan `DEBUG=False`, `ALLOWED_HOSTS` eksplisit, `SECRET_KEY` kuat, dan rahasia tidak ada di Git.
- [ ] Uji HTTPS redirect, cookie Secure, HSTS, CSRF, X-Frame-Options, Referrer-Policy, dan Permissions-Policy melalui response headers.
- [ ] Uji batas login `django-axes` dan timeout sesi tiap peran.
- [ ] Audit CSP. Saat ini CSP masih mengandung `unsafe-inline`; refactor inline script/style ke file statis atau gunakan nonce/hash sebelum menyebut CSP ketat.
- [ ] Pastikan log tidak memuat jurnal, pesan bantuan, catatan tindak lanjut, password, atau kunci enkripsi.
- [ ] Jalankan uji Mode Latihan melalui DevTools Network sebelum penggunaan lapangan.

## 8. Syarat sebelum rilis uji

DIRI+ belum boleh disebut siap produksi atau siap digunakan siswa nyata sebelum:

1. Izin sekolah dan persetujuan wali sesuai kebijakan sekolah telah diperoleh.
2. Konten psikoedukasi ditelaah Guru BK/dosen dan kontak/rujukan resmi diverifikasi.
3. HTTPS staging, backup/restore uji, serta `check --deploy` selesai.
4. Pemeriksaan aksesibilitas dan performa dicatat.
5. Temuan Tahap 7 yang ditunda (audit privasi dan cakupan CRUD/RBAC) diselesaikan atau secara eksplisit diterima sebagai risiko oleh pihak yang berwenang.

## 9. Hasil yang perlu dicatat dari lingkungan Laragon

Simpan hasil command berikut ke log rilis internal (hapus rahasia sebelum membagikan):

```powershell
python --version
python manage.py check
python manage.py check --deploy
python manage.py test
python manage.py collectstatic --noinput
```

Jangan menyertakan `.env`, kredensial database, `FIELD_ENCRYPTION_KEY`, atau `BACKUP_ENCRYPTION_KEY` pada log yang dibagikan.
