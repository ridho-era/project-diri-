# Prompt Pengerjaan Lanjutan DIRI+ v2.1

**Mengacu pada PRD DIRI+ v2.1 dan baseline proyek yang sudah berjalan**  
Tanggal snapshot: 1 Desember 2026  
Stack: Django 5.2.x, MySQL 8, Laragon, Django Templates, Bootstrap 5 lokal, JavaScript ringan.

Dokumen ini menggantikan prompt pengerjaan awal yang menganggap proyek dimulai dari nol. Proyek DIRI+ saat ini sudah memiliki struktur aplikasi, model, migrasi, template, rute, dashboard tiga aktor, dan 25 tes otomatis yang dilaporkan lulus. Tujuan prompt lanjutan adalah **mengaudit, melengkapi, dan menguji kode yang sudah ada**, bukan membangun ulang proyek.

---

## 1. Baseline proyek saat ini

### Lingkungan kerja

- OS: Windows 10.
- Server lokal: Laragon.
- Folder proyek yang digunakan: `D:\laragon\www\diri+`.
- Virtual environment: `venv` yang sudah ada di dalam proyek.
- Database: MySQL Laragon; nama database, user, password, host, dan port mengikuti `.env` lokal. Jangan mengasumsikan nama database atau mengganti isinya.
- Django: 5.2.x.
- Log/artefak lokal yang sebelumnya diperiksa menunjukkan Python 3.14. Selalu pastikan versi aktif dengan `python --version`; jangan mengganti interpreter yang sudah berfungsi tanpa alasan dan pemeriksaan kompatibilitas.

### Hasil terakhir yang dilaporkan pengguna

```text
python manage.py check
System check identified no issues (0 silenced).

python manage.py test
Found 25 test(s).
Ran 25 tests ...
OK
```

Hasil ini adalah baseline yang sudah dicapai. Jangan mengklaim seluruh kriteria PRD sudah lulus hanya berdasarkan 25 tes tersebut. Pengujian manual, kelengkapan matriks CRUD, uji SUS, telaah konten BK, audit privasi, aksesibilitas, dan hardening produksi masih harus dibuktikan.

### Struktur aplikasi yang sudah tersedia

```text
diri+/
├── manage.py
├── config/
├── apps/
│   ├── accounts/
│   ├── school/
│   ├── core/
│   ├── emotions/
│   ├── situations/
│   ├── reflection/
│   ├── dashboard/
│   └── feedback/
├── templates/
│   ├── accounts/
│   ├── core/
│   ├── siswa/
│   ├── guru/
│   ├── admin_panel/
│   ├── feedback/
│   └── partials/
├── static/
│   ├── css/
│   ├── js/
│   └── vendor/bootstrap/
├── scripts/
├── docs/
├── requirements.txt
└── requirements-production.txt
```

Migrasi sudah tersedia di aplikasi. `AUTH_USER_MODEL = "accounts.User"` sudah digunakan. Jangan membuat ulang proyek Django, jangan menghapus migrasi, dan jangan mengganti model User.

### Implementasi yang ditemukan dalam paket proyek

| Area | Implementasi yang sudah ada |
|---|---|
| Akun | Login terpisah di `/masuk/`, logout POST, ganti password, profil akun, pembatasan login, timeout sesi |
| Akun siswa | Pendaftaran mandiri ditutup; `/daftar/` hanya halaman informasi; Admin membuat akun di `/admin-panel/siswa/baru/` dengan password sementara acak |
| Persetujuan | Akun dibuat dengan `consent_at` kosong; siswa mengganti password sementara lalu memberi persetujuan sendiri; waktu dan versi persetujuan disimpan |
| Konten publik | Beranda, emosi, kartu situasi, jeda, refleksi, strategi, bantuan, dan halaman informasi |
| Refleksi | Mode Latihan berjalan di JavaScript; Mode Jurnal memiliki tindakan simpan eksplisit |
| Data pribadi | `JournalEntry.note` dan `HelpRequest.teacher_note` menggunakan `EncryptedTextField` Fernet |
| Siswa | CRUD jurnal, berbagi/cabut berbagi, ekspor jurnal, permintaan bantuan, profil, dan hapus akun |
| Guru BK | CRUD konten, kelas, pengelolaan siswa kelas, jurnal dibagikan, permintaan bantuan, ringkasan, audit, observasi tugas |
| Admin | CRUD akun Guru BK/siswa, pengelolaan kelas, pengaturan, moderasi konten, audit/CSV, retensi, umpan balik, observasi |
| Umpan balik | Model `FeedbackSession`, `FeedbackAnswer`, `TaskObservation`; formulir 10 butir SUS; daftar/ekspor/hapus di panel Admin |
| Operasional | `purge_expired`, skrip backup/restore MySQL terenkripsi, panduan deployment VPS |

**Catatan cakupan tes:** pada paket yang diperiksa, `apps/feedback/tests.py`, `apps/emotions/tests.py`, `apps/situations/tests.py`, dan `apps/reflection/tests.py` masih berupa placeholder. Suite yang lulus belum sama dengan pengujian menyeluruh semua entitas dan operasi dalam matriks CRUD PRD.

---

## 2. Blok Konteks — tempel di awal setiap chat pengerjaan

```text
Kamu adalah senior Django developer yang membantu melanjutkan proyek DIRI+.
Proyek ini BUKAN proyek baru. Periksa struktur dan kode yang sudah ada sebelum memberi perubahan.

CARA KERJA:
- Saya menggunakan Windows 10, PowerShell, Laragon, dan virtual environment yang sudah ada.
- Folder proyek saat ini: D:\laragon\www\diri+ (jika path lokal saya berubah, ikuti path yang saya berikan).
- Saya tidak memakai agent. Berikan file lengkap untuk setiap file yang perlu diubah, selalu tulis path file sebelum kode.
- Berikan perintah terminal secara terpisah, berurutan, dan khusus PowerShell Windows.
- Berikan checklist uji manual dan kemungkinan error setelah kode.
- Jangan mengubah file yang tidak terkait. Jangan merapikan ulang seluruh proyek tanpa alasan.
- Jangan membuat ulang project Django, aplikasi, model, URL, template, atau migrasi yang sudah ada.
- Sebelum menambah model/rute, periksa apakah sudah ada. Bila sudah ada, lengkapi implementasi yang ada.
- Jangan menghapus migrasi, menjalankan flush, memakai --fake, menghapus database, atau membuat database baru sebagai solusi rutin.
- Jangan meminta atau menampilkan isi .env. Jangan pernah menaruh SECRET_KEY, FIELD_ENCRYPTION_KEY, password database, atau password akun nyata di jawaban.
- Jalankan makemigrations hanya bila model benar-benar berubah. Jelaskan konsekuensi migrasi sebelum perintah migrate.

PRODUK:
DIRI+ adalah media psikoedukasi pengenalan emosi dan refleksi diri untuk siswa kelas X SMA.
Bukan diagnosis, bukan konseling darurat, dan bukan pengganti Guru BK.

TIGA AKTOR:
- Siswa: akun dibuat oleh Admin. Siswa tidak mendaftar sendiri. Siswa menerima alias + password sementara, mengganti password pada login awal, lalu membaca dan menyetujui informasi penggunaan data. Siswa dapat mengelola jurnal dan permintaan bantuan miliknya sendiri.
- Guru BK: akun dibuat oleh Admin. Guru BK mengelola konten dan kelas miliknya, mengelola siswa dalam kelasnya, membaca hanya jurnal yang sedang dibagikan siswa, serta menindaklanjuti permintaan bantuan.
- Admin: akun utama dibuat dengan createsuperuser. Admin membuat akun Guru BK dan siswa, mengatur situs, kelas, audit, retensi, dan moderasi konten. Admin TIDAK boleh membaca isi jurnal, pesan permintaan bantuan, atau teacher_note.

KEBIJAKAN AKUN SISWA YANG BERLAKU:
1. Pendaftaran mandiri dinonaktifkan. GET /daftar/ hanya menampilkan informasi bahwa akun disediakan Admin.
2. Admin membuat siswa dari /admin-panel/siswa/baru/, memilih alias dan kelas aktif. Sistem menghasilkan password sementara acak dan menampilkannya satu kali.
3. Akun baru memiliki must_change_password=True. Siswa wajib mengganti password sebelum menggunakan area akun.
4. StudentProfile dibuat dengan consent_at kosong dan consent_version kosong.
5. Persetujuan tidak dicentang atau dicatat oleh Admin. Siswa sendiri membaca teks aktif dan menyetujui pada halaman persetujuan. Simpan consent_at dan consent_version setelah tindakan siswa.
6. Izin sekolah dan persetujuan wali sesuai ketentuan diperoleh di luar sistem sebelum akun siswa nyata digunakan.
7. SchoolClass.join_code tetap dikelola Guru BK, tetapi tidak menjadi sarana pendaftaran siswa pada kebijakan saat ini.

ATURAN PRIVASI/KEAMANAN:
- RBAC di sisi server pada setiap view. Queryset dibatasi pemilik/kelas. Akses silang data dijawab 404 bila sesuai aturan.
- Mode Latihan: jawaban hanya di memori halaman browser, tidak dikirim ke server, tidak menggunakan localStorage/sessionStorage. Cetak/unduh diproses di browser.
- Mode Jurnal: data disimpan hanya setelah siswa menekan tombol Simpan; jurnal pribadi secara bawaan; berbagi ke Guru BK per entri dan dapat dicabut.
- Catatan jurnal dan catatan tindak lanjut dienkripsi Fernet. FIELD_ENCRYPTION_KEY harus tetap sama untuk data yang sudah tersimpan.
- JournalEntry dan HelpRequest tidak boleh didaftarkan di Django Admin.
- Tidak ada diagnosis, skor emosi, klasifikasi risiko, pemindaian kata kunci jurnal, chatbot yang menafsirkan curhat, atau notifikasi otomatis dari isi jurnal.
- Tidak ada tracker pihak ketiga, CDN, atau font eksternal.
- Tombol bantuan ke /bantuan/ tersedia di semua halaman.
- Hapus akun siswa menghapus profil, jurnal, dan permintaan bantuan terkait. Kelas yang masih memiliki siswa tidak dapat dihapus.
- Mobile-first, target WCAG 2.1 AA, Bahasa Indonesia sederhana dan tidak menghakimi.
- Semua data seed adalah dummy. Konfirmasi sebelum penghapusan.

BASELINE TES:
python manage.py check: lulus.
python manage.py test: 25 tes lulus pada hasil terakhir yang dilaporkan pengguna.
Jangan menurunkan cakupan tes atau menghapus tes agar hasil tampak lulus.

PRD yang berlaku: PRD_DIRI_Plus_v2.1_Implementasi.md.
```

---

## 3. Cara menggunakan prompt lanjutan

1. Gunakan PRD v2.1 sebagai sumber kebutuhan yang berlaku.
2. Tempel Blok Konteks di atas pada awal chat baru.
3. Tempel hasil perintah `tree`/daftar file dan isi file terkait. Jangan tempel `.env`.
4. Berikan prompt tahap yang sedang dikerjakan. Untuk tahap 7, sertakan semua file `apps/feedback/`, `apps/dashboard/tests.py`, bagian views dashboard terkait feedback/observasi, URL, dan template Admin/Guru BK.
5. Minta AI mengaudit implementasi terlebih dahulu, mencatat yang sudah ada, yang kurang, dan yang perlu diuji. Baru setelah itu minta perubahan.
6. Jalankan tes di terminal sendiri. Jika lulus, simpan perubahan dengan Git commit. Jika gagal, gunakan Prompt Perbaikan Error di bagian akhir.

Perintah aman untuk memulai sesi audit:

```powershell
cd "D:\laragon\www\diri+"
.\venv\Scripts\Activate.ps1
python --version
python manage.py check
python manage.py test
```

Jangan jalankan `makemigrations` atau `migrate` hanya untuk mengulang pemeriksaan.

---

## 4. Tahap 0–6: Audit dan penutupan celah implementasi

Tahap 0 sampai 6 sudah memiliki kode pada paket proyek. Prompt di bawah ini digunakan untuk mengaudit dan memperbaiki celah, bukan membuat ulang.

### Tahap 0 — Fondasi proyek dan database

```text
TAHAP 0 — AUDIT FONDASI PROYEK YANG SUDAH BERJALAN.
Periksa config/settings.py, config/urls.py, requirements.txt, .env.example, struktur apps/, dan migrasi.
Jangan membuat ulang project atau database.

Verifikasi:
1. AUTH_USER_MODEL tetap accounts.User.
2. TIME_ZONE Asia/Jakarta, LANGUAGE_CODE id, USE_TZ aktif.
3. Konfigurasi MySQL utf8mb4 mengambil DB_NAME/DB_USER/DB_PASSWORD/DB_HOST/DB_PORT dari .env.
4. WhiteNoise dan staticfiles tidak merusak rendering ketika DEBUG=True maupun collectstatic ketika produksi.
5. FIELD_ENCRYPTION_KEY wajib valid dan tidak dicetak/log ke output.
6. django-axes, session timeout, CSRF, X-Frame-Options, CSP dasar, dan konfigurasi cookie diperiksa.
7. Tidak ada rahasia dalam Git.

Tunjukkan hanya perubahan yang diperlukan. Jangan meminta saya mengirim .env. Berikan perintah aman dan checklist.
```

### Tahap 1 — Akun, peran, kelas, dan login

```text
TAHAP 1 — AUDIT AKUN DAN RBAC YANG SUDAH BERJALAN.
Periksa apps/accounts/, apps/school/, middleware, URL, template login/consent/registration_closed, dan dashboard Admin.
Jangan menambahkan registrasi mandiri.

Verifikasi alur:
1. /masuk/ adalah halaman login mandiri dan terpisah dari beranda.
2. /daftar/ hanya halaman informasi, tidak memiliki POST yang membuat akun.
3. Admin membuat akun siswa dari /admin-panel/siswa/baru/; sistem membuat password sementara acak yang tampil sekali.
4. Akun baru wajib mengganti password. Setelah itu siswa harus menyetujui versi SiteSetting aktif.
5. Consent baru dicatat oleh tindakan siswa, bukan saat Admin membuat akun.
6. Guru BK dibuat oleh Admin dan wajib mengganti password sementara.
7. Sesi siswa 60 menit; Guru BK/Admin 30 menit tanpa aktivitas. django-axes membatasi percobaan login.
8. RoleRequiredMixin/decorator menolak aktor lain dan queryset difilter pemilik/kelas.
9. Tidak ada field identitas siswa seperti nama lengkap, NISN, alamat, atau email pada tabel User.
10. Kode kelas tetap dapat diatur Guru BK tetapi tidak membuka registrasi siswa.

Perbaiki hanya penyimpangan yang ditemukan. Tambahkan tes yang belum ada, jangan mengubah kebijakan.
```

### Tahap 2 — Fondasi konten

```text
TAHAP 2 — AUDIT MODEL DAN SEED KONTEN.
Periksa model di apps/core/, apps/emotions/, apps/situations/, apps/reflection/ dan command seed_dummy.
Jangan membuat model duplikat.

Verifikasi:
1. Data emosi, kartu situasi, opsi emosi, strategi, langkah jeda, pertanyaan refleksi, kontak BK, rujukan, dan halaman statis mempunyai status terbit/draf serta urutan.
2. Seed idempoten dan hanya memakai data dummy.
3. Bahasa konten tidak menghakimi dan tidak memberi diagnosis.
4. Relasi konten yang masih digunakan tidak dapat dihapus secara tidak aman.
5. Kontak BK dummy ditandai placeholder; rujukan darurat hanya terbit setelah verifikasi sekolah.

Bila struktur model sudah berbeda dari PRD tetapi memang digunakan oleh kode, dokumentasikan pemetaan tanpa merusak migrasi. Tambahkan tes model/seed jika belum ada.
```

### Tahap 3 — Antarmuka publik

```text
TAHAP 3 — AUDIT ANTARMUKA PUBLIK.
Periksa templates/base.html, navbar/footer/help button, apps/core/, apps/emotions/, apps/situations/, apps/reflection/, static/css/, static/js/.

Verifikasi:
1. Pengunjung tanpa login melihat menu publik yang ringkas; tidak ada tombol Daftar mandiri.
2. Beranda memiliki Mulai tanpa login dan Masuk dengan akun sekolah.
3. Modul emosi, kartu situasi, jeda, strategi, bantuan, dan halaman informasi tersedia.
4. Konten publik hanya menampilkan is_published=True.
5. Pilihan emosi pada Kartu Situasi diproses di browser tanpa menyimpan pilihan pribadi ke server.
6. Tombol bantuan tetap terlihat dan rujukan/kontak yang belum sah tetap diberi label placeholder.
7. PageStat tidak merekam IP, user-agent, atau identitas pengunjung.
8. 404/500 memuat navigasi bantuan.

Jangan menulis ulang desain bila tidak perlu. Berikan daftar tautan yang perlu dites dan perbaikan terarah.
```

### Tahap 4 — Refleksi dan CRUD siswa

```text
TAHAP 4 — AUDIT MODE LATIHAN, MODE JURNAL, DAN CRUD SISWA.
Periksa apps/reflection/, apps/dashboard/views.py, apps/dashboard/forms.py, static/js/reflection.js, serta template refleksi/jurnal/permintaan/profil.

Verifikasi:
1. Mode Latihan tidak mengirim jawaban melalui fetch, XHR, form POST, localStorage, atau sessionStorage. Cetak/unduh berjalan pada browser.
2. Mode Jurnal memberi peringatan privasi dan hanya menyimpan setelah tombol Simpan ke jurnal ditekan.
3. Jurnal pribadi default; shared_with_teacher default False; siswa dapat mencabut berbagi.
4. Guru hanya melihat jurnal yang dibagikan dan masih aktif dari kelasnya.
5. note dan teacher_note tersimpan sebagai ciphertext Fernet di database.
6. Siswa A tidak dapat read/update/delete jurnal atau permintaan milik siswa B.
7. Permintaan siswa hanya dapat diubah saat status Baru; siswa dapat menarik permintaan.
8. Hapus akun meminta konfirmasi password dan menghapus profil, jurnal, dan permintaan bantuan.
9. Ekspor jurnal hanya mengekspor milik sendiri.

Tambahkan tes yang belum ada. Jangan menonaktifkan enkripsi atau mengubah data menjadi plaintext demi kemudahan tes.
```

### Tahap 5 — Dashboard Guru BK

```text
TAHAP 5 — AUDIT DASHBOARD GURU BK.
Periksa views, forms, urls, templates/guru, dan apps/dashboard/tests.py.

Verifikasi:
1. Semua view Guru BK membatasi data berdasarkan kelas milik user tersebut.
2. Guru BK dapat CRUD konten, tetapi relasi konten yang masih digunakan dilindungi.
3. Guru dapat CRUD kelas miliknya. Kelas berisi siswa hanya dapat dinonaktifkan; kode gabung dapat dibuat ulang/dimatikan.
4. Guru hanya melihat alias/status siswa kelasnya; dapat reset password sementara, nonaktifkan, pindah kelas, dan menghapus akun sesuai prosedur.
5. Guru membaca jurnal dibagikan secara read-only. Entri hilang setelah siswa mencabut izin.
6. Guru membaca dan memperbarui status/catatan tindak lanjut permintaan bantuan untuk siswa kelasnya.
7. Ringkasan kelas hanya ditampilkan bila jumlah siswa memenuhi ambang minimal 5; data hanya agregat.
8. AuditLog tidak memuat isi jurnal, pesan, atau catatan tindak lanjut.

Tambahkan tes untuk guru A versus guru B dan semua operasi yang belum dicakup.
```

### Tahap 6 — Dashboard Admin

```text
TAHAP 6 — AUDIT DASHBOARD ADMIN.
Periksa routes dan views /admin-panel/, forms, templates/admin_panel, apps/core/admin.py, apps/reflection/admin.py, serta purge_expired.

Verifikasi:
1. Admin dapat membuat/mengelola akun Guru BK dan mengatur password sementara.
2. Admin dapat membuat siswa: alias + kelas aktif; password acak ditampilkan satu kali; consent tetap kosong sampai siswa sendiri menyetujui.
3. Admin dapat melihat alias/kelas/status siswa dan mengaktif/nonaktifkan/menghapus akun.
4. Admin dapat mengelola kelas global, pengaturan situs, moderasi konten, log audit, umpan balik, observasi, dan retensi.
5. Tidak ada view, template, export, search, atau Django Admin yang menampilkan note, message, atau teacher_note.
6. JournalEntry dan HelpRequest tidak terdaftar di Django Admin.
7. Penghapusan membutuhkan POST + konfirmasi; kelas berisi siswa tidak dapat dihapus.
8. purge_expired menghapus jurnal lewat masa retensi dan akun siswa nonaktif >12 bulan; uji dengan data dummy terlebih dahulu.
9. URL Django Admin berasal dari DJANGO_ADMIN_PATH di .env.

Tambahkan tes untuk celah yang ditemukan. Jangan menambah izin Admin untuk membaca data pribadi.
```

---

## 5. Tahap 7 — Pengujian dan Umpan Balik (tahap aktif berikutnya)

**Jangan membangun modul feedback dari nol.** Dalam paket proyek, sebagian besar implementasi sudah ada:

- `apps/feedback/models.py`: `FeedbackSession`, `FeedbackAnswer`, `TaskObservation`.
- `apps/feedback/forms.py`: sepuluh pertanyaan SUS, skor keterbacaan/navigasi, saran, dan form observasi tugas.
- `apps/feedback/views.py` dan `urls.py`: `/umpan-balik/`, `/guru/observasi/`, `/guru/observasi/baru/`.
- `apps/dashboard/views.py` dan `urls.py`: Admin melihat, ekspor, dan menghapus hasil umpan balik/observasi.
- Template umpan balik dan Admin/Guru BK sudah ada.

**Celah yang sudah diketahui:** `apps/feedback/tests.py` masih placeholder; tes SUS yang ada hanya satu tes di `apps/dashboard/tests.py`. Suite 25 tes belum membuktikan seluruh matriks CRUD.

### Prompt Tahap 7

```text
TAHAP 7 — LENGKAPI PENGUJIAN DAN UMPAN BALIK DI PROYEK YANG SUDAH ADA.

Konteks:
- Django 5.2.x, MySQL 8 Laragon, tiga aktor.
- python manage.py check lulus.
- python manage.py test lulus 25/25 pada baseline terakhir.
- Modul feedback sudah memiliki FeedbackSession, FeedbackAnswer, TaskObservation, form SUS, observasi Guru BK, dan halaman Admin. Jangan membuat duplikat.

FILE YANG HARUS DIPERIKSA:
- apps/feedback/models.py
- apps/feedback/forms.py
- apps/feedback/views.py
- apps/feedback/urls.py
- apps/feedback/tests.py
- apps/dashboard/tests.py
- apps/dashboard/views.py (bagian feedback, observasi, admin)
- apps/dashboard/urls.py
- templates/feedback/
- templates/guru/observation_list.html
- templates/admin_panel/feedback.html
- templates/admin_panel/observations.html

TUGAS:
1. Audit form SUS: 10 butir skala 1–5. Pertahankan teks Indonesia yang sudah ada kecuali ada alasan metodologis. Pastikan jawaban wajib tervalidasi server-side.
2. Pastikan perhitungan SUS benar: butir ganjil = jawaban - 1; butir genap = 5 - jawaban; jumlah kontribusi dikali 2,5. Nilai akhir 0–100. Uji batas minimum/maksimum dan satu contoh hitung.
3. Pastikan `feedback_enabled=False` membuat `/umpan-balik/` tidak menerima respons; saat True, GET/POST berhasil.
4. Pastikan FeedbackAnswer tidak terhubung ke user dan tidak menyimpan nama, NISN, email, IP, atau identitas langsung. Kode sesi harus acak dan tidak berisi identitas. Beri peringatan agar saran teks tidak memuat nama/masalah pribadi.
5. Uji TaskObservation untuk lima tugas. Guru BK hanya dapat membaca/mengelola observasi yang dibuatnya; session_code milik pengamat lain tidak boleh dipakai. Admin dapat membaca, menghapus, dan mengekspor observasi.
6. Uji Admin dapat melihat, menghapus dengan konfirmasi POST, dan mengekspor umpan balik CSV. CSV harus memuat 10 nilai SUS dan skor yang dihitung; hindari kolom identitas.
7. Tambahkan suite tes di apps/feedback/tests.py. Hindari menaruh semua tes di satu file yang sudah terlalu besar.
8. Buat suite tes CRUD/RBAC terstruktur yang mengacu pada matriks CRUD PRD 4.1: untuk setiap entitas dan peran, uji operasi yang diizinkan berhasil dan operasi yang tidak diizinkan ditolak (404/403 sesuai rancangan). Prioritaskan akses silang siswa, lintas kelas Guru BK, larangan Admin melihat catatan, serta method GET/POST yang benar.
9. Lengkapi tes fitur publik dan refleksi pada apps/emotions/tests.py, apps/situations/tests.py, dan apps/reflection/tests.py yang saat ini masih placeholder.
10. Buat checklist uji manual tiga aktor (Siswa A, Siswa B, Guru BK, Admin) dan checklist audit privasi:
    - HeidiSQL: note dan teacher_note tampak sebagai ciphertext `fernet$...`, bukan plaintext.
    - DevTools Network: Mode Latihan tidak mengirim jawaban; Mode Jurnal baru mengirim setelah Simpan.
    - Akses siswa A/B dan guru dari kelas lain ditolak.
    - Cabut berbagi membuat entri hilang dari tampilan Guru BK.
    - Hapus akun siswa menghapus profil, jurnal, dan permintaan bantuan.
11. Buat lembar observasi lima tugas: cari materi emosi, buka kartu situasi, selesaikan refleksi, temukan strategi, temukan kontak BK. Catat berhasil/tidak, perlu bantuan, dan durasi; catatan tidak boleh berisi identitas.
12. Berikan rumus SUS dan cara membaca target proyek (SUS ≥ 68). Jelaskan bahwa hasil hanya menilai usability, bukan efektivitas klinis.

BATASAN:
- Jangan menambahkan diagnosis, skor emosi, pemindaian jurnal, atau deteksi risiko otomatis.
- Jangan mengumpulkan jawaban refleksi sebagai data umpan balik.
- Jangan menyimpan identitas responden pada FeedbackSession/FeedbackAnswer.
- Jangan menghapus atau mengubah tes yang sudah lulus supaya hasil tampak baik.
- Jangan membuat migrasi bila tidak ada perubahan model.

KELUARAN:
A. Ringkasan gap yang ditemukan.
B. File lengkap untuk setiap file yang berubah/ditambah, dengan path.
C. Perintah terminal berurutan.
D. Checklist uji otomatis dan manual.
E. Kriteria lulus Tahap 7 sesuai PRD.
```

### Kriteria Tahap 7 selesai bila

- [ ] Form SUS 10 butir, feedback toggle, observasi lima tugas, serta Admin CSV/daftar/hapus sudah diuji.
- [ ] Suite tes mencakup matriks CRUD dan RBAC yang relevan, bukan hanya halaman sukses.
- [ ] Tes Mode Latihan/Mode Jurnal dan audit enkripsi sudah tersedia.
- [ ] Checklist manual dengan Siswa A, Siswa B, Guru BK, dan Admin selesai.
- [ ] Uji keterpahaman dan SUS dilaksanakan hanya setelah izin yang diperlukan diperoleh.
- [ ] Hasil SUS dan tugas uji dicatat; target proyek adalah SUS ≥68 dan ≥80% tugas selesai tanpa bantuan berlebihan.

---

## 6. Tahap 8 — Hardening dan Rilis

Paket kode sudah memiliki sebagian fondasi keamanan, CSP dasar, WhiteNoise, skrip backup/restore terenkripsi, `purge_expired`, README, dan panduan deployment VPS. Audit dulu sebelum menambah kode baru.

### Prompt Tahap 8

```text
TAHAP 8 — AUDIT HARDENING DAN PERSIAPAN RILIS DIRI+.

Periksa config/settings.py, middleware, urls, templates, static, scripts/backup_mysql.py,
scripts/restore_mysql.py, apps/dashboard/management/commands/purge_expired.py,
README.md, docs/DEPLOYMENT_VPS.md, requirements-production.txt.
Jangan menganggap persiapan yang ada otomatis aman/siap produksi.

TUGAS:
1. Audit konfigurasi DEBUG=False, ALLOWED_HOSTS, HTTPS, SECURE_SSL_REDIRECT, cookie Secure,
   CSRF Secure, HSTS, X_FRAME_OPTIONS=DENY, CSP, Referrer-Policy, Permissions-Policy,
   password hasher, django-axes, session timeout, dan URL Django Admin rahasia.
2. Jalankan dan analisis `python manage.py check --deploy` pada konfigurasi staging/produksi.
   Jangan mematikan pemeriksaan hanya untuk menyembunyikan warning. Bedakan warning yang perlu
   diperbaiki dengan setting yang memerlukan HTTPS/domain nyata.
3. Audit aksesibilitas: label form, alt text, heading order, fokus terlihat, kontras WCAG 2.1 AA,
   keyboard penuh, target sentuh minimal 44 px, prefers-reduced-motion, dan lebar 360 px.
   Target Lighthouse accessibility minimal 90.
4. Audit performa: semua Bootstrap/font/script berasal dari lokal; tidak ada CDN/tracker; ukuran
   halaman awal di bawah 500 KB; target halaman utama ≤3 detik pada profil jaringan uji yang
   disepakati. Optimasi gambar ke WebP bila diperlukan.
5. Jalankan `collectstatic --noinput`, verifikasi manifest WhiteNoise dan uji semua halaman
   pada konfigurasi DEBUG=False di staging.
6. Uji backup MySQL terenkripsi dan restore ke database uji terpisah. Pastikan BACKUP_ENCRYPTION_KEY
   berbeda dari FIELD_ENCRYPTION_KEY dan kedua kunci disimpan terpisah dari backup. Uji rotasi
   backup 30 hari.
7. Uji `purge_expired` terhadap data dummy yang kedaluwarsa dan yang masih berlaku. Jadwalkan
   dengan Windows Task Scheduler setelah prosedur restore diuji.
8. Lengkapi README instalasi lokal, panduan Guru BK/Admin, prosedur pemulihan, dan panduan deploy.
9. Jangan menggunakan akun dummy atau data uji pada produksi. Jangan membuka akun siswa nyata
   sebelum izin sekolah/wali dan pemeriksaan konten resmi diselesaikan.

KELUARAN:
- Daftar temuan keamanan/aksesibilitas/performa.
- File lengkap yang benar-benar perlu diubah.
- Perintah validasi untuk Windows/Laragon dan konfigurasi staging.
- Checklist akhir rilis uji terbatas; jangan mengklaim siap produksi tanpa bukti hasil uji.
```

---

## 7. Prompt Perbaikan Error

```text
Saya mengerjakan DIRI+ versi 2.1 (Django 5.2.x, MySQL Laragon, tiga aktor).
Kondisi baseline: python manage.py check lulus; python manage.py test lulus 25/25 sebelum perubahan ini.

Tahap: [isi tahap]
Perintah yang saya jalankan:
[tempel perintah]
Traceback lengkap:
[tempel traceback]
File terkait:
[tempel isi file lengkap yang relevan; jangan sertakan .env]

Tolong:
1. Jelaskan penyebab error secara singkat dan tunjukkan file/baris sumbernya.
2. Berikan solusi paling kecil yang menjaga aturan PRD v2.1.
3. Jika file diubah, berikan isi file lengkap, bukan potongan.
4. Berikan perintah terminal PowerShell berurutan.
5. Berikan tes regresi agar 25 tes yang sudah lulus tidak rusak.

Jangan menghapus migrasi, menghapus database, memakai --fake, menonaktifkan enkripsi/RBAC,
atau mengubah tes agar sekadar lulus. Jangan meminta saya membagikan rahasia dari .env.
```

---

## 8. Urutan kerja mulai dari kondisi sekarang

1. **Commit baseline 25 tes lulus**. Pastikan `.env`, `venv`, database, cache, dan file backup tidak ikut Git.
2. **Lanjut Tahap 7**, audit modul feedback yang sudah ada; tambahkan tes yang belum tersedia sebelum menambah fitur baru.
3. Selesaikan pengujian matriks CRUD/RBAC dan audit privasi manual.
4. Lakukan uji SUS dan lima tugas pengguna setelah izin sekolah/wali yang relevan tersedia. Tinjau konten dengan Guru BK/dosen dan verifikasi kontak resmi.
5. **Lanjut Tahap 8**, audit keamanan, aksesibilitas, performa, backup/restore, dan dokumentasi.
6. Revisi proposal agar konsisten dengan kebijakan akun siswa dibuat Admin, jurnal opt-in, dan tata kelola data versi 2.1.
7. Fitur P2 seperti PWA dan ekspor PDF per modul dikerjakan setelah semua kriteria MVP lulus.

Perintah checkpoint awal:

```powershell
cd "D:\laragon\www\diri+"
.\venv\Scripts\Activate.ps1
git status
python manage.py check
python manage.py test
```

Jika seluruhnya lulus dan perubahan sudah disimpan, commit:

```powershell
git add .
git commit -m "checkpoint: baseline 25 tests passed"
```

**Keamanan arsip:** saat mengirim ZIP proyek untuk diperiksa, keluarkan `.env`, `venv/`, `__pycache__/`, file `.pyc`, database lokal, dan backup. Sertakan `.env.example` yang tidak berisi rahasia.
