# PRD DIRI+

**Product Requirements Document — Website Interaktif Pengenalan Emosi dan Refleksi Diri Siswa Kelas X SMA**

Versi 2.0 (revisi: tiga aktor dan CRUD) · 1 Desember 2026 · Penyusun: Iqbal Hari Saputra (2411080121) · Turunan dari Proposal UTS Pengembangan Teknologi BK, UIN Raden Intan Lampung

## 1. Ringkasan Produk

DIRI+ (Diri, Identifikasi emosi, Respons adaptif, Introspeksi/refleksi) adalah website responsif berbahasa Indonesia yang membantu siswa kelas X SMA mengenali emosi dan berlatih refleksi diri sebagai pelengkap layanan bimbingan pribadi. Sistem memiliki tiga aktor, yaitu **Siswa**, **Guru BK**, dan **Admin**. Setiap aktor punya akun, hak akses, dan operasi CRUD (Create, Read, Update, Delete) pada data yang menjadi tanggung jawabnya.

**Posisi produk:** media psikoedukasi dan latihan awal. DIRI+ bukan alat diagnosis, bukan konseling darurat, dan bukan pengganti guru BK.

### 1.1 Tujuan

1. Menyediakan materi pengenalan emosi, kartu situasi, latihan jeda, dan lembar refleksi yang mudah dipakai di telepon genggam.
2. Memberi siswa ruang pribadi untuk menyimpan, mengubah, dan menghapus jurnal refleksi miliknya sendiri.
3. Memberi Guru BK alat untuk mengelola konten, kelas, dan permintaan bantuan yang diajukan siswa secara sukarela.
4. Memberi Admin kendali atas akun, pengaturan sistem, dan keamanan.
5. Menjaga privasi: data minimal, jurnal pribadi secara bawaan, dan hanya terbaca guru bila siswa membagikannya.
6. Mendukung uji fungsi dan uji pengguna terbatas sesuai Bab 3.6 proposal.

### 1.2 Indikator Keberhasilan (bukan klaim efektivitas klinis)

| Indikator | Target awal |
| --- | --- |
| Keberhasilan 5 tugas uji pengguna siswa (cari materi emosi, buka kartu situasi, selesaikan refleksi, temukan strategi, temukan kontak BK) | ≥ 80% tugas selesai tanpa bantuan berlebihan |
| Skor kemudahan penggunaan (SUS) | ≥ 68 (di atas rata-rata) |
| Uji fungsi dan CRUD | 100% fitur inti dan seluruh operasi pada matriks CRUD (4.1) lolos |
| Uji hak akses | 0 pelanggaran: siswa tidak dapat membuka data siswa lain; guru tidak dapat membuka jurnal yang tidak dibagikan; Admin tidak dapat membaca isi jurnal lewat antarmuka |
| Waktu muat halaman di jaringan 3G cepat | ≤ 3 detik untuk halaman utama |
| Audit etika dan privasi | Catatan jurnal terenkripsi di database; hapus akun menghapus seluruh data siswa; tidak ada nama lengkap atau NISN tersimpan |

## 2. Keputusan Arsitektur Kunci

| Keputusan | Pilihan | Alasan |
| --- | --- | --- |
| Aktor | Tiga: **Siswa, Guru BK, Admin**; satu model pengguna kustom dengan field `role` | CRUD berbasis peran; sederhana dan mudah diuji |
| Akun siswa | Ada. Daftar mandiri memakai kode kelas dari Guru BK; hanya alias (nama panggilan) dan password, tanpa nama lengkap, NISN, atau surel wajib | Dibutuhkan untuk CRUD jurnal pribadi dengan data tetap minimal |
| Jawaban refleksi | **Mode Latihan** (bawaan, tanpa login): hanya di browser, tidak disimpan. **Mode Jurnal** (login): tersimpan di server hanya bila siswa menekan Simpan | Selaras proposal 2.7: penyimpanan dibuka setelah tujuan, durasi, akses, penghapusan, dan persetujuan ditetapkan (lihat 11.1) |
| Privasi jurnal | Pribadi secara bawaan; catatan dienkripsi di database; guru hanya melihat entri yang dibagikan siswa | Kerahasiaan sesuai prinsip BK |
| Otorisasi | RBAC di sisi server: mixin pada view, queryset selalu difilter pemilik/kelas | Mencegah akses antar akun |
| Antarmuka CRUD | Halaman dashboard buatan sendiri (list, tambah, ubah, hapus) untuk tiap aktor; Django Admin hanya jalur darurat superuser | CRUD dapat didemonstrasikan dan diuji |
| Rendering | Server-side (Django Templates) + JavaScript ringan | Cepat di perangkat murah; fullstack dalam satu proyek |
| Statistik | Agregat anonim kunjungan; ringkasan kelas hanya tampil bila ≥ 5 siswa | Mencegah identifikasi individu |
| Akses offline | Lembar kerja cetak dan, opsional, PWA tahap lanjut | Proposal 2.4: digital hanya pilihan pendukung |

## 3. Ruang Lingkup

### 3.1 Dalam Lingkup (MVP)

Beranda dan petunjuk, Kenali Emosi, Kartu Situasi, Jeda sebelum Merespons, Lembar Refleksi (mode Latihan dan mode Jurnal), Ringkasan Strategi, Hubungi Guru BK, halaman Privasi dan Batas Layanan; registrasi dan login tiga aktor; CRUD jurnal dan permintaan bantuan oleh siswa; CRUD konten, kelas, dan tindak lanjut oleh Guru BK; CRUD akun dan pengaturan oleh Admin; formulir umpan balik uji; statistik agregat.

### 3.2 Di Luar Lingkup

Diagnosis atau skor psikologis; klasifikasi atau deteksi risiko otomatis (termasuk pemindaian kata kunci pada jurnal); chatbot/AI yang menafsirkan curhat; forum atau fitur sosial antar siswa; pengiriman jurnal otomatis ke guru tanpa tindakan siswa; aplikasi mobile native.

## 4. Pengguna dan Peran

| Aktor | Akun | Area akses | Kebutuhan utama |
| --- | --- | --- | --- |
| **Siswa** | Daftar mandiri dengan kode kelas; alias + password | Halaman publik dan `/siswa/` | Belajar emosi, menulis jurnal pribadi, meminta bantuan bila ingin |
| **Guru BK** | Dibuat oleh Admin | `/guru/` | Mengelola konten dan kelas, menanggapi permintaan bantuan, membaca jurnal yang dibagikan siswa |
| **Admin** | Dibuat saat instalasi (`createsuperuser`) | `/admin-panel/` | Mengelola akun, pengaturan, audit, dan backup |

Pengunjung tanpa login tetap dapat memakai halaman publik dan Mode Latihan.

**Persona hipotetis:** siswa kelas X, memakai telepon genggam, menginginkan materi ringkas, tidak ingin jawabannya diketahui teman, kuota terbatas.

### 4.1 Matriks CRUD per Aktor

C = Create, R = Read, U = Update, D = Delete. Tanda — berarti tidak ada akses.

| Entitas | Siswa | Guru BK | Admin |
| --- | --- | --- | --- |
| Akun siswa | C (daftar), R/U profil sendiri, D akun sendiri | R (kelasnya), U (reset password, nonaktifkan, pindah kelas) | R, U, D |
| Akun Guru BK | — | R/U profil sendiri | C, R, U, D |
| Akun Admin | — | — | R, U profil sendiri |
| Kelas dan kode gabung | R (lewat kode saat daftar) | C, R, U, D (kelas miliknya) | R, U, D (semua) |
| Jurnal Refleksi | C, R, U, D (milik sendiri) | R (hanya entri yang dibagikan siswa kelasnya) | — (tanpa akses isi) |
| Permintaan Bantuan | C, R, D (milik sendiri); U selama status Baru | R, U (status dan catatan tindak lanjut) | R (ringkasan tanpa isi) |
| Emosi, Kartu Situasi, Strategi, Langkah Jeda, Pertanyaan Refleksi | R | C, R, U, D | R, U, D (moderasi) |
| Kontak BK, Rujukan Darurat, Halaman Statis | R | C, R, U, D | C, R, U, D |
| Umpan balik uji dan observasi tugas | C (formulir anonim) | C, R (observasi tugas) | R, D, ekspor |
| Pengaturan situs | — | — | C, R, U, D |
| Log audit | — | R (aksi milik sendiri) | R |

## 5. Kebutuhan Fungsional

Prioritas: **P0** wajib MVP, **P1** penting, **P2** opsional.

### 5.1 Beranda dan Petunjuk (P0)

- FR-01: Menampilkan tujuan DIRI+, cara pakai singkat, dan pernyataan batas layanan.
- FR-02: Menampilkan ringkasan privasi (data apa yang disimpan dan siapa yang dapat membacanya) serta tombol **Mulai tanpa login**, **Masuk**, dan **Daftar**.
- FR-03: Tombol "Butuh bicara dengan seseorang?" tampil permanen di header/footer semua halaman.

### 5.2 Kenali Emosi (P0)

- FR-04: Daftar kartu emosi dasar (misal: senang, sedih, marah, takut, kecewa, malu, cemas ringan, bangga) dengan deskripsi, ciri umum, dan contoh.
- FR-05: Setiap kartu memuat pesan bahwa setiap orang dapat merasakan hal berbeda.
- FR-06: Halaman detail emosi dengan penjelasan singkat dan tautan ke strategi yang relevan.

### 5.3 Kartu Situasi (P0)

- FR-07: Daftar kartu situasi sehari-hari (kritik, salah paham, gugup presentasi, nilai tidak sesuai harapan, dll.).
- FR-08: Siswa memilih satu atau lebih kemungkinan emosi dari pilihan; sistem menampilkan umpan balik edukatif tanpa penilaian benar/salah yang menghakimi ("Banyak orang bisa merasakan ini, dan orang lain mungkin merasakan hal berbeda").
- FR-09: Pemilihan siswa diproses di browser dan tidak dikirim ke server.
- FR-10: Tombol "Lewati" dan "Kartu berikutnya".

### 5.4 Jeda sebelum Merespons (P0)

- FR-11: Panduan bertahap: berhenti sejenak, perhatikan napas, beri nama emosi, pertimbangkan pilihan.
- FR-12: Penghitung napas sederhana (animasi CSS/JS) dengan opsi mengurangi gerakan (menghormati `prefers-reduced-motion`).

### 5.5 Lembar Refleksi (P0)

- FR-13: Empat langkah: situasi, emosi dan kekuatannya, kebutuhan, respons yang bisa dipilih. Setiap langkah dapat dilewati.
- FR-14: **Mode Latihan** (bawaan, tanpa login): jawaban hanya ada di memori halaman, tanpa request ke server dan tanpa `localStorage`. Siswa dapat mencetak atau mengunduh hasilnya sendiri; semuanya hilang saat halaman ditutup.
- FR-15: **Mode Jurnal** (siswa login): tombol "Simpan ke jurnal saya" bersifat opsional. Tanpa menekannya, tidak ada yang tersimpan. Operasi CRUD jurnal diatur di 5.11.
- FR-16: Pesan tetap di lembar refleksi: "Jika kamu merasa tidak aman atau sangat tertekan, segera hubungi guru BK atau orang dewasa tepercaya", disertai tautan ke halaman bantuan.
- FR-17: Peringatan sebelum memulai yang menyebut mode aktif: "Jawabanmu tidak tersimpan" (Latihan) atau "Akan tersimpan di jurnal pribadimu dan hanya kamu yang bisa membacanya, kecuali kamu membagikannya" (Jurnal).

### 5.6 Ringkasan Strategi (P0)

- FR-18: Pilihan strategi (menulis, jeda aman, napas perlahan, berbicara dengan orang tepercaya, meminta bantuan) dari tabel `Strategy`.
- FR-19: Siswa memilih satu langkah praktis yang ingin dicoba; ditampilkan sebagai kartu ringkasan yang dapat dicetak.
- FR-20: Pernyataan bahwa strategi tidak menggantikan bantuan profesional.

### 5.6a Hubungi Guru BK (P0)

- FR-21: Menampilkan kontak resmi layanan BK (ruang BK, jam layanan, nomor/surel resmi sekolah) yang diisi admin.
- FR-22: Tidak menampilkan kontak pribadi tanpa izin; bila kontak belum diisi, tampil penanda "akan dilengkapi sekolah".
- FR-23: Daftar rujukan bantuan darurat resmi yang dikelola admin dan diverifikasi sebelum rilis.
- FR-24: Penjelasan bahwa website bukan layanan konseling darurat.

### 5.7 Halaman Informasi (P0)

- FR-25: Halaman Privasi, Batas Layanan, Tentang DIRI+, dan Aksesibilitas (konten dari model `PageContent`).

### 5.8 Umpan Balik Uji Pengguna (P1)

- FR-26: Formulir anonim berisi 10 butir SUS (skala 1–5), kemudahan membaca/navigasi, dan saran teks bebas.
- FR-27: Pencatatan keberhasilan 5 tugas uji oleh pengamat melalui admin (bukan oleh siswa) tanpa nama.
- FR-28: Ekspor hasil agregat (CSV) dari admin, dengan skor SUS terhitung otomatis.
- FR-29: Formulir dapat diaktifkan/dinonaktifkan admin (hanya aktif saat uji).

### 5.9 Pengelolaan Konten oleh Guru BK (P0)

- FR-30: CRUD emosi, kartu situasi beserta opsi emosinya, langkah jeda, pertanyaan refleksi, strategi, kontak BK, rujukan darurat, dan halaman statis lewat dashboard `/guru/konten/` (daftar, tambah, ubah, hapus dengan konfirmasi).
- FR-31: Status draf/terbit dan kolom urutan tampil untuk setiap konten; arsip (kembali ke draf) tersedia sebagai alternatif hapus.
- FR-32: Konten yang sudah terbit dan terhubung ke data lain (misalnya emosi yang dipakai kartu situasi) tidak dapat dihapus sebelum relasinya dilepas; sistem menampilkan pesan penjelas.
- FR-33: Riwayat perubahan (siapa, kapan, aksi) tercatat di log audit.
- FR-34: Dasbor statistik agregat kunjungan per halaman per hari.

### 5.10 Autentikasi, Registrasi, dan Otorisasi (P0)

- FR-35: Satu halaman Masuk (`/masuk/`) untuk ketiga aktor; setelah login pengguna diarahkan ke dashboard sesuai peran.
- FR-36: Registrasi siswa (`/daftar/`): kode kelas dari Guru BK, alias, password (minimal 8 karakter), dan persetujuan penggunaan data (kotak centang wajib). Tidak meminta nama lengkap, NISN, alamat, atau surel.
- FR-37: Akun Guru BK dibuat Admin dengan password sementara yang wajib diganti saat login pertama.
- FR-38: Lupa password siswa direset oleh Guru BK kelasnya (password sementara); lupa password Guru BK direset oleh Admin.
- FR-39: Otorisasi per peran di setiap view. Akses ke data milik aktor lain dijawab 404 agar keberadaan data tidak terungkap.
- FR-40: Batas percobaan login (`django-axes`); sesi berakhir otomatis setelah 60 menit tanpa aktivitas untuk siswa dan 30 menit untuk Guru BK dan Admin.
- FR-41: Siswa tetap dapat memakai fitur publik tanpa login.

### 5.11 Aktor Siswa: CRUD (P0)

Entitas utama: Jurnal Refleksi, Permintaan Bantuan, dan profil.

- FR-42 (Create jurnal): dari lembar refleksi atau form `/siswa/jurnal/baru/`. Kolom: tanggal, situasi, emosi, intensitas 1–5, kebutuhan, respons/strategi yang dipilih, dan catatan bebas. Semua kolom kecuali tanggal bersifat opsional.
- FR-43 (Read jurnal): daftar jurnal milik sendiri (terbaru dulu, filter bulan dan emosi) dan halaman detail; hanya pemilik yang dapat membuka.
- FR-44 (Update jurnal): ubah isi entri kapan saja; tampil keterangan "diubah pada …".
- FR-45 (Delete jurnal): hapus entri dengan konfirmasi; penghapusan permanen, tanpa tempat sampah di server.
- FR-46 (Bagikan): sakelar "Bagikan ke Guru BK" per entri, mati secara bawaan, dapat dicabut kapan saja, dengan keterangan jelas siapa yang bisa membaca.
- FR-47 (Permintaan Bantuan): Create lewat form singkat (pesan opsional maksimal 500 karakter, waktu yang diinginkan); Read daftar permintaan dan statusnya (Baru, Dibaca, Dijadwalkan, Selesai); Update selama status Baru; Delete (tarik permintaan) kapan saja.
- FR-48 (Profil): ubah alias dan password; **Hapus Akun** menghapus profil, seluruh jurnal, dan permintaan bantuan milik siswa setelah konfirmasi password.
- FR-49: Ekspor jurnal sendiri ke berkas teks atau cetak.
- FR-50: Pernyataan tetap di area jurnal: "Jurnal ini bukan pemantauan. Jika kamu merasa tidak aman, hubungi guru BK sekarang."

### 5.12 Aktor Guru BK: CRUD (P0)

- FR-51 (Kelas): CRUD kelas (nama, tahun ajaran, aktif/nonaktif) dan kode gabung acak yang dapat dibuat ulang atau dinonaktifkan. Kelas yang masih berisi siswa tidak dapat dihapus, hanya dinonaktifkan.
- FR-52 (Siswa di kelasnya): Read daftar alias dan status; Update: reset password sementara, nonaktifkan, pindah kelas; Delete akun atas permintaan siswa atau wali (tercatat di log audit tanpa isi data).
- FR-53 (Konten): CRUD konten sesuai 5.9.
- FR-54 (Jurnal dibagikan): Read saja untuk entri yang dibagikan siswa kelasnya, dengan penanda "sudah dibaca". Tidak ada Update atau Delete. Entri yang dicabut siswa langsung hilang dari daftar.
- FR-55 (Permintaan Bantuan): Read dan Update status serta catatan tindak lanjut (catatan internal, tidak terbaca Admin); filter berdasarkan status.
- FR-56 (Ringkasan kelas): jumlah siswa aktif, jumlah entri per minggu, dan sebaran emosi agregat, hanya tampil bila ≥ 5 siswa agar individu tidak teridentifikasi.
- FR-57 (Kontak): CRUD kontak BK dan rujukan darurat (FR-21 sampai FR-24).
- FR-58: Sistem tidak memberi skor, peringkat risiko, atau notifikasi otomatis berdasarkan isi jurnal. Tindak lanjut selalu menjadi keputusan Guru BK.

### 5.13 Aktor Admin: CRUD (P0)

- FR-59 (Akun Guru BK): CRUD (buat, lihat, ubah, nonaktifkan, hapus) dan reset password.
- FR-60 (Akun siswa): Read daftar (alias, kelas, status), Update (aktifkan/nonaktifkan), Delete. Tanpa akses ke isi jurnal dan catatan tindak lanjut.
- FR-61 (Pengaturan situs): CRUD nama sekolah, teks persetujuan beserta versinya, masa retensi jurnal, saklar formulir umpan balik, dan kontak Admin.
- FR-62 (Moderasi): menyunting atau menyembunyikan konten dan halaman statis.
- FR-63 (Log audit): Read dan ekspor (siapa, aksi, objek, waktu; tanpa isi data pribadi).
- FR-64 (Umpan balik uji): Read, hapus, dan ekspor CSV beserta skor SUS.
- FR-65 (Retensi): perintah terjadwal menghapus jurnal yang melewati masa retensi dan akun nonaktif lebih dari 12 bulan; dapat dijalankan manual oleh Admin.
- FR-66: Akun Admin dibuat lewat `createsuperuser`. Django Admin hanya untuk superuser sebagai jalur darurat dan tidak mendaftarkan model `JournalEntry` maupun `HelpRequest`.

### 5.14 Fitur Tahap Lanjut (P2)

- Mode cetak/lembar kerja PDF per modul untuk akses tanpa internet.
- PWA (service worker) agar materi dapat dibuka offline.
- Pilihan ukuran huruf dan kontras tinggi.
- Ilustrasi dan teks alternatif untuk seluruh gambar.

## 6. Kebutuhan Non-Fungsional

| Kategori | Persyaratan |
| --- | --- |
| Privasi | Data siswa minimal (alias, kelas, isi jurnal yang ditulis sendiri); tanpa nama lengkap, NISN, atau alamat; catatan jurnal terenkripsi di database; tanpa pelacak pihak ketiga; hapus akun menghapus seluruh data siswa |
| Otorisasi | RBAC di sisi server pada setiap view; queryset selalu difilter pemilik/kelas; uji otomatis untuk akses silang antar akun |
| Keamanan | HTTPS di produksi, password di-hash (PBKDF2/Argon2), CSRF, proteksi XSS (autoescape), batas percobaan login, URL Django Admin tidak default, `DEBUG=False`, rahasia di `.env` |
| Integritas data | Konfirmasi sebelum hapus, transaksi atomik untuk operasi multi-tabel, validasi form di sisi server |
| Kinerja | Halaman ringan (< 500 KB), aset di-host sendiri, gambar WebP |
| Aksesibilitas | Target WCAG 2.1 AA: kontras memadai, navigasi keyboard, label form, teks alternatif, ukuran sentuh ≥ 44 px |
| Responsif | Mobile-first; diuji di lebar 360 px sampai desktop |
| Bahasa | Bahasa Indonesia sederhana, tidak menghakimi, tanpa label seperti "bermasalah" atau "tidak normal" |
| Ketersediaan | Cukup untuk uji terbatas; backup database harian terenkripsi |
| Pemeliharaan | Kode terstruktur per aplikasi Django, migrasi terversi, dokumentasi setup |

## 7. Arsitektur Sistem

### 7.1 Gambaran

```
[Siswa]   [Guru BK]   [Admin]
    \         |         /
     ── HTTP(S) ───────
         |
[Browser: HTML + CSS + JS]   (Mode Latihan: jawaban hanya di sini)
         |
[Web server: Laragon Apache/Nginx; produksi: Nginx + Gunicorn]
         |
[Django 5.2]
  ├─ Auth + RBAC (role: siswa / guru_bk / admin)
  ├─ Halaman publik : emosi, situasi, jeda, strategi, bantuan
  ├─ /siswa/        : jurnal, permintaan bantuan, profil      (CRUD)
  ├─ /guru/         : konten, kelas, siswa, tindak lanjut     (CRUD)
  ├─ /admin-panel/  : akun, pengaturan, audit, retensi        (CRUD)
  └─ ORM
         |
[MySQL 8 : diri_plus]   (catatan jurnal terenkripsi Fernet; kunci di .env)
```

### 7.2 Stack Teknologi

| Lapisan | Teknologi |
| --- | --- |
| Backend | Python 3.12, Django 5.2 LTS |
| Autentikasi | Django auth dengan custom user `accounts.User` (field `role`), `django-axes` untuk batas login |
| Database | MySQL 8 (dari Laragon), charset `utf8mb4`, collation `utf8mb4_unicode_ci` |
| Driver DB | `mysqlclient` (alternatif jika gagal dipasang di Windows: `PyMySQL`) |
| Frontend | Django Templates, Bootstrap 5 (di-host lokal), JavaScript ringan (Alpine.js atau vanilla JS) |
| Form | `django-crispy-forms` + `crispy-bootstrap5` (opsional) |
| Enkripsi | `cryptography` (Fernet) untuk catatan jurnal dan catatan tindak lanjut |
| Konfigurasi | `python-decouple` atau `django-environ` (file `.env`) |
| Statis | WhiteNoise untuk produksi sederhana |
| Ekspor | Modul `csv` bawaan Python |
| Pengujian | `django.test` atau `pytest-django`, Lighthouse |
| Produksi (opsional) | Gunicorn + Nginx pada VPS, atau hosting kampus |

### 7.3 Struktur Proyek

```
diri_plus/
├── manage.py
├── .env                    # rahasia + FIELD_ENCRYPTION_KEY, tidak masuk Git
├── requirements.txt
├── config/                 # settings, urls, wsgi
├── apps/
│   ├── accounts/           # User (role), registrasi, login, profil, reset password, mixin RBAC
│   ├── core/               # beranda, halaman statis, kontak BK, statistik, SiteSetting, AuditLog
│   ├── school/             # SchoolClass, kode gabung
│   ├── emotions/           # kartu emosi
│   ├── situations/         # kartu situasi dan opsi emosi
│   ├── reflection/         # langkah jeda, pertanyaan, strategi, JournalEntry, HelpRequest
│   ├── dashboard/          # view CRUD Guru BK (/guru/) dan Admin (/admin-panel/)
│   └── feedback/           # formulir uji pengguna anonim
├── templates/              # base, public/, siswa/, guru/, admin_panel/
├── static/                 # css, js, img, font (lokal)
└── docs/                   # PRD, panduan setup
```

## 8. Model Data (MySQL)

Tabel konten memiliki `is_published`, `order`, `created_at`, `updated_at`. Data pribadi siswa dibatasi pada alias, kelas, serta isi jurnal dan permintaan bantuan yang ditulis siswa sendiri; tidak ada kolom nama lengkap, NISN, atau alamat. **`AUTH_USER_MODEL` harus ditetapkan ke `accounts.User` sebelum `migrate` pertama.**

| Model | Field utama | Keterangan |
| --- | --- | --- |
| `User` (accounts) | username (alias), password, role (`siswa`/`guru_bk`/`admin`), is\_active, must\_change\_password | Satu model untuk tiga aktor |
| `StudentProfile` | user (1–1), school\_class (FK), consent\_at, consent\_version | Profil siswa tanpa nama lengkap |
| `SchoolClass` | name, school\_year, join\_code (unik), owner (FK Guru BK), is\_active | Kelas dan kode gabung |
| `Emotion` | name, slug, description, common\_signs, example, color, icon | Kartu emosi |
| `SituationCard` | title, scenario, hint | Kartu situasi |
| `SituationEmotion` | situation (FK), emotion (FK), educational\_note | Opsi emosi per situasi, tanpa kunci benar/salah yang menghakimi |
| `PauseStep` | title, instruction, duration\_seconds | Langkah jeda |
| `ReflectionQuestion` | step\_no, prompt, helper\_text, is\_skippable | Pertanyaan refleksi |
| `Strategy` | title, description, category, safety\_note | Pilihan strategi respons |
| `EmotionStrategy` | emotion (FK), strategy (FK) | Relasi emosi ke strategi |
| `JournalEntry` | student (FK User), entry\_date, situation, emotion (FK, opsional), intensity (1–5, opsional), need, chosen\_strategy (FK, opsional), note (terenkripsi), shared\_with\_teacher, shared\_at, created\_at, updated\_at | Jurnal pribadi siswa |
| `HelpRequest` | student (FK User), message (opsional, ≤ 500), preferred\_time, status (Baru/Dibaca/Dijadwalkan/Selesai), teacher\_note (terenkripsi), handled\_by (FK), created\_at, updated\_at | Permintaan bantuan sukarela |
| `BKContact` | label, description, phone, email, service\_hours, location, is\_placeholder | Kontak resmi layanan BK |
| `EmergencyResource` | name, description, contact, verified\_at | Rujukan darurat resmi |
| `PageContent` | slug, title, body | Privasi, Batas Layanan, Tentang |
| `SiteSetting` | school\_name, consent\_text, consent\_version, journal\_retention\_days, feedback\_enabled | Pengaturan oleh Admin |
| `AuditLog` | actor (FK), action, model, object\_id, timestamp | Pengganti ChangeLog; tanpa isi data pribadi |
| `PageStat` | date, page\_slug, visits (unik date + page\_slug) | Agregat harian anonim |
| `FeedbackSession`, `FeedbackAnswer`, `TaskObservation` | sesi, butir SUS, keberhasilan tugas | Instrumen uji, tanpa identitas |

**Relasi:** `User` 1–1 `StudentProfile` N—1 `SchoolClass` N—1 `User` (Guru BK pemilik); `User` (siswa) 1—N `JournalEntry` dan 1—N `HelpRequest`; `SituationCard` 1—N `SituationEmotion` N—1 `Emotion`; `Emotion` N—N `Strategy` melalui `EmotionStrategy`; `FeedbackSession` 1—N `FeedbackAnswer`.

**Aturan hapus:** menghapus akun siswa menghapus (CASCADE) profil, jurnal, dan permintaan bantuannya; `SchoolClass` diproteksi (PROTECT) selama masih ada siswa; konten yang masih dipakai relasi diproteksi.

## 9. Rute (URL)

| URL | Fungsi | Akses |
| --- | --- | --- |
| `/` | Beranda dan petunjuk | Publik |
| `/kenali-emosi/`, `/kenali-emosi/<slug>/` | Daftar dan detail emosi | Publik |
| `/kartu-situasi/`, `/kartu-situasi/<id>/` | Daftar dan latihan kartu | Publik |
| `/jeda/`, `/strategi/`, `/bantuan/` | Jeda, ringkasan strategi, hubungi guru BK | Publik |
| `/refleksi/` | Lembar refleksi (Mode Latihan; Mode Jurnal bila login) | Publik / Siswa |
| `/halaman/<slug>/` | Privasi, batas layanan, tentang | Publik |
| `/umpan-balik/` | Formulir uji pengguna anonim | Publik, bila diaktifkan |
| `/masuk/`, `/keluar/`, `/daftar/` | Login, logout, registrasi siswa dengan kode kelas | Publik |
| `/akun/ganti-password/` | Ganti password | Login |
| `/siswa/` | Dashboard siswa | Siswa |
| `/siswa/jurnal/`, `/siswa/jurnal/baru/` | Daftar (R) dan tambah (C) jurnal | Siswa |
| `/siswa/jurnal/<id>/`, `.../ubah/`, `.../hapus/` | Detail (R), ubah (U), hapus (D) jurnal milik sendiri | Siswa pemilik |
| `/siswa/permintaan/` (+ `baru`, `<id>/ubah`, `<id>/hapus`) | CRUD permintaan bantuan | Siswa pemilik |
| `/siswa/profil/`, `/siswa/profil/hapus-akun/` | Ubah profil, hapus akun | Siswa |
| `/guru/` | Dashboard Guru BK | Guru BK |
| `/guru/konten/<jenis>/` (+ `baru`, `<id>/ubah`, `<id>/hapus`) | CRUD emosi, kartu situasi, strategi, jeda, pertanyaan, kontak, halaman | Guru BK |
| `/guru/kelas/` (+ `baru`, `<id>/ubah`, `<id>/hapus`) | CRUD kelas dan kode gabung | Guru BK |
| `/guru/siswa/`, `/guru/siswa/<id>/reset-password/` | Daftar siswa kelas, reset, nonaktifkan | Guru BK |
| `/guru/jurnal-dibagikan/` | Baca entri yang dibagikan siswa | Guru BK |
| `/guru/permintaan/`, `/guru/permintaan/<id>/` | Baca dan ubah status serta catatan tindak lanjut | Guru BK |
| `/guru/ringkasan/` | Ringkasan agregat kelas (≥ 5 siswa) | Guru BK |
| `/admin-panel/` | Dashboard Admin | Admin |
| `/admin-panel/guru/` (+ `baru`, `<id>/ubah`, `<id>/hapus`) | CRUD akun Guru BK | Admin |
| `/admin-panel/siswa/` | Daftar, aktifkan/nonaktifkan, hapus akun siswa | Admin |
| `/admin-panel/pengaturan/` | Pengaturan situs dan retensi | Admin |
| `/admin-panel/audit/`, `/admin-panel/umpan-balik/` | Log audit, hasil umpan balik dan ekspor CSV | Admin |
| `/<kode-rahasia>-admin/` | Django Admin (jalur darurat) | Superuser |

## 10. Alur Pengguna

1. Beranda → baca petunjuk dan privasi → Mulai tanpa login, Masuk, atau Daftar.
2. Pilih topik: Kenali Emosi atau Refleksi Diri.
3. Kartu Situasi: baca contoh → pilih kemungkinan emosi → umpan balik edukatif.
4. Lembar Refleksi: jawab atau lewati tiap langkah (Mode Latihan, atau Mode Jurnal bila login).
5. Ringkasan Strategi: pilih satu langkah praktis → cetak jika perlu.
6. Bantuan: lihat jalur menghubungi guru BK. Pengguna dapat kembali ke beranda kapan saja.

**Alur Siswa:** daftar dengan kode kelas → masuk → Refleksi → pilih Simpan ke jurnal (opsional) → lihat, ubah, atau hapus entri → bila ingin, bagikan entri ke Guru BK atau ajukan permintaan bantuan → keluar.

**Alur Guru BK:** masuk → buat kelas dan bagikan kode gabung → kelola konten (draf → terbit) → baca permintaan bantuan dan entri yang dibagikan → perbarui status dan catatan tindak lanjut → lihat ringkasan kelas.

**Alur Admin:** masuk → buat akun Guru BK → atur pengaturan situs dan masa retensi → pantau log audit → ekspor umpan balik uji → jalankan backup.

## 11. Keamanan, Privasi, dan Etika

- **Minimisasi data:** tidak ada kolom nama lengkap, NISN, atau alamat. Alias dipilih siswa sendiri dan boleh bukan nama asli.
- **Enkripsi:** catatan jurnal dan catatan tindak lanjut dienkripsi di level aplikasi (Fernet). Kunci disimpan di `.env`, bukan di database, dan dicadangkan terpisah dari backup database.
- **Pemisahan akses:** Admin tidak memiliki antarmuka untuk membaca isi jurnal. Django Admin hanya untuk superuser dan tidak mendaftarkan `JournalEntry` maupun `HelpRequest`.
- **Tanpa pelacakan:** tidak ada Google Analytics, Meta Pixel, atau font/CDN pihak ketiga. Statistik hanya hitungan per halaman per hari.
- **Log:** log audit mencatat aksi dan objek, tidak mencatat isi. Log server tidak merekam isi form.
- **Keamanan Django:** `SECURE_SSL_REDIRECT`, cookie sesi dan CSRF `secure`, `X_FRAME_OPTIONS=DENY`, Content-Security-Policy dasar, validasi password, `django-axes`.
- **Persetujuan:** kotak centang wajib saat registrasi dengan versi teks yang tercatat. Untuk siswa di bawah 18 tahun, izin sekolah dan persetujuan wali diperoleh di luar sistem sesuai ketentuan sekolah sebelum kode kelas dibagikan.
- **Batas otomatisasi:** sistem tidak mendiagnosis, tidak mengklasifikasikan risiko, tidak memindai kata kunci pada jurnal, dan tidak memutuskan tindak lanjut.
- **Konten sensitif:** kolom catatan diberi peringatan agar tidak menulis nama orang lain atau rincian yang tidak perlu. Pesan keselamatan dan tombol bantuan tampil di area jurnal.
- **Data dummy:** seluruh demonstrasi dan seed memakai data dummy.
- **Backup:** dump MySQL terjadwal, terenkripsi, disimpan di lokasi terbatas dengan rotasi 30 hari.

### 11.1 Tata Kelola Data Jurnal

Tabel ini memenuhi syarat proposal 2.7 sebelum penyimpanan data dibuka.

| Aspek | Ketentuan |
| --- | --- |
| Tujuan | Latihan refleksi pribadi siswa dan bahan percakapan konseling bila siswa memilih membagikan |
| Jenis data | Alias, kelas, entri jurnal (situasi, emosi, intensitas, kebutuhan, respons, catatan), permintaan bantuan |
| Pihak yang dapat mengakses | Pemilik entri; Guru BK kelasnya hanya untuk entri yang dibagikan; Admin tidak mengakses isi |
| Durasi simpan | Usulan 180 hari sejak entri terakhir diubah (diatur Admin bersama sekolah); akun nonaktif lebih dari 12 bulan dihapus |
| Penghapusan | Siswa menghapus entri atau akun kapan saja; penghapusan permanen. Salinan di backup hilang melalui rotasi 30 hari |
| Persetujuan | Persetujuan saat registrasi, izin sekolah, dan persetujuan wali sesuai ketentuan sekolah |

## 12. Panduan Setup Lingkungan (Laragon, Windows)

1. Pasang **Laragon Full**; jalankan *Start All* (Apache/Nginx + MySQL 8).
2. Buka HeidiSQL (bawaan Laragon) atau phpMyAdmin, lalu buat database:

   ```sql
   CREATE DATABASE diri_plus CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

   Pada pengembangan lokal, `root` biasanya tanpa password; **untuk produksi buat pengguna khusus** dengan hak terbatas.
3. Pasang Python 3.12 (Laragon tidak menyertakan Python bawaan). Pastikan `python --version` berjalan di terminal.
4. Buat folder `C:\laragon\www\diri_plus`, lalu:

   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install "django==5.2.*" mysqlclient python-decouple whitenoise cryptography django-axes
   django-admin startproject config .
   ```

   Buat app di folder `apps/`: accounts, core, school, emotions, situations, reflection, dashboard, feedback.
5. Buat kunci enkripsi dan isi `.env`:

   ```bash
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```

   ```
   SECRET_KEY=ganti-dengan-kunci-acak
   FIELD_ENCRYPTION_KEY=hasil-perintah-di-atas
   DEBUG=True
   DB_NAME=diri_plus
   DB_USER=root
   DB_PASSWORD=
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```
6. Di `settings.py`: `ENGINE='django.db.backends.mysql'` dengan `OPTIONS={'charset':'utf8mb4'}`, `LANGUAGE_CODE='id'`, `TIME_ZONE='Asia/Jakarta'`, **`AUTH_USER_MODEL='accounts.User'`**, `LOGIN_URL='/masuk/'`. Tulis model `User` lebih dulu **sebelum** `migrate` pertama, karena mengganti user model setelah migrasi sulit dilakukan.
7. Jalankan:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py createsuperuser   # akun Admin
   python manage.py runserver
   ```
8. Siapkan data uji: perintah `seed_dummy` membuat 1 Admin, 1 Guru BK, 1 kelas dengan kode gabung, 2 siswa dummy, dan konten contoh.
9. Jika `mysqlclient` gagal dipasang, pakai `pip install pymysql` dan tambahkan `import pymysql; pymysql.install_as_MySQLdb()` di `config/__init__.py`.
10. Opsional: Laragon *Auto Virtual Hosts* (misal `diri-plus.test`) dengan proxy ke `runserver`.

## 13. Rencana Pengujian dan Kriteria Penerimaan

| Jenis | Cara | Kriteria lulus |
| --- | --- | --- |
| Telaah isi BK | Lembar penilaian ahli/guru BK (skala Likert) | Kategori layak; semua catatan konten keliru diperbaiki |
| Uji fungsi | Daftar periksa Lampiran 3 + tes otomatis Django | 100% fitur inti berjalan; tidak ada tautan rusak |
| Uji CRUD per aktor | Tes otomatis dan uji manual dengan 3 akun untuk setiap operasi di matriks 4.1 | Operasi sukses untuk peran berhak dan ditolak (404/403) untuk peran lain |
| Uji hak akses | Siswa A mencoba membuka, mengubah, dan menghapus data siswa B; guru membuka jurnal yang tidak dibagikan; Admin mencari isi jurnal | 0 akses berhasil |
| Uji keterpahaman | 5 tugas uji, observasi | ≥ 80% tugas selesai tanpa bantuan berlebihan |
| Uji kemudahan | SUS dan angket singkat | SUS ≥ 68; hambatan berulang diperbaiki |
| Audit privasi | Cek kolom catatan di HeidiSQL (terenkripsi), request jaringan pada Mode Latihan, hapus akun siswa | Catatan tidak terbaca di database; Mode Latihan tidak mengirim jawaban; semua baris siswa terhapus |
| Aksesibilitas | Lighthouse, uji keyboard, layar 360 px | Skor aksesibilitas ≥ 90; navigasi keyboard penuh |
| Keamanan | `manage.py check --deploy`, uji CSRF/XSS dasar, uji batas login | Tanpa peringatan kritis |

Jumlah peserta uji ditentukan berdasarkan izin sekolah dan arahan dosen. Hasil uji digunakan untuk perbaikan desain, bukan klaim efektivitas.

## 14. Peta Jalan Pengembangan

| Tahap | Cakupan | Keluaran |
| --- | --- | --- |
| 0. Persiapan | Setup Laragon, repo Git, proyek Django, koneksi MySQL | Proyek berjalan di `localhost` |
| 1. Akun dan peran | Custom `User` (role), `SchoolClass` dan kode gabung, registrasi siswa, login/logout, mixin RBAC, reset password | Tiga aktor dapat login ke dashboard masing-masing |
| 2. Fondasi konten | Model konten, migrasi, seed dummy | Data contoh tersedia |
| 3. Antarmuka publik | Template dasar, beranda, Kenali Emosi, Kartu Situasi, Jeda, Strategi, Bantuan | Halaman publik responsif |
| 4. Refleksi dan CRUD siswa | Mode Latihan, CRUD `JournalEntry` dengan enkripsi, bagikan ke Guru BK, CRUD `HelpRequest`, profil dan hapus akun | Seluruh CRUD aktor Siswa |
| 5. Dashboard Guru BK | CRUD konten, kelas, siswa, jurnal dibagikan, permintaan bantuan, ringkasan kelas | Seluruh CRUD aktor Guru BK |
| 6. Dashboard Admin | CRUD akun Guru BK, pengelolaan siswa, pengaturan, log audit, retensi, umpan balik | Seluruh CRUD aktor Admin |
| 7. Pengujian | Formulir SUS, tes RBAC dan CRUD, statistik, audit privasi | Instrumen uji siap |
| 8. Hardening dan rilis | Aksesibilitas, keamanan, kinerja, dokumentasi, deploy | Rilis uji terbatas |

## 15. Risiko dan Mitigasi

| Risiko | Dampak | Mitigasi |
| --- | --- | --- |
| Jurnal siswa bocor dari database atau backup | Pelanggaran privasi serius | Enkripsi field, kunci terpisah dari backup, backup terenkripsi, akses server terbatas |
| Guru membaca entri yang tidak dibagikan | Kepercayaan siswa hilang | Hanya entri berstatus dibagikan yang dapat dibaca; uji RBAC; log audit |
| Siswa menulis hal berat di jurnal yang tidak dipantau | Kebutuhan bantuan tak terlihat | Pesan keselamatan tetap, tombol bantuan permanen, fitur Permintaan Bantuan, penjelasan oleh Guru BK bahwa jurnal bukan pemantauan |
| Persetujuan wali/sekolah belum ada | Registrasi siswa tidak boleh dibuka | Uji awal hanya Mode Latihan tanpa akun; akun siswa dibuka setelah izin |
| Siswa mengira website memberi diagnosis | Salah tafsir | Tanpa skor atau label; pernyataan batas layanan di tiap modul |
| Koneksi atau perangkat terbatas | Akses tidak merata | Aset ringan, mode cetak, PWA tahap lanjut |
| Kontak BK belum tersedia | Jalur bantuan kosong | Penanda placeholder; rilis uji ditunda sampai kontak diverifikasi |
| Kunci enkripsi hilang | Catatan jurnal tidak terbaca | Cadangan kunci terpisah dan terdokumentasi |
| Akun Guru BK atau Admin diambil alih | Data kelas terbuka | Password kuat, `django-axes`, sesi singkat, URL Django Admin tidak default |
| `mysqlclient` gagal dipasang | Pengembangan tertunda | Alternatif PyMySQL |
| Waktu pengembangan terbatas | Fitur tidak selesai | Prioritaskan tahap 1–5; tunda fitur P2 |
| Proposal tidak selaras dengan PRD (1.6, 2.7, 3.4 menyebut tanpa akun dan tanpa penyimpanan jawaban) | Dosen melihat inkonsistensi | Revisi proposal: jurnal opt-in, akun siswa dengan data minimal, dan tata kelola data pada 11.1 |

## 16. Pertanyaan Terbuka

1. Apakah tiga aktor (Siswa, Guru BK, Admin) sudah sesuai maksudmu, atau salah satunya perlu diganti (misalnya Orang Tua atau Kepala Sekolah)?
2. Apakah sekolah dan wali menyetujui penyimpanan jurnal di server? Bila belum, aktifkan hanya Mode Latihan pada uji awal.
3. Berapa masa retensi jurnal yang disepakati (usulan 180 hari)?
4. Apakah sekolah sasaran sudah ditentukan dan siapa yang mengisi kontak BK resmi?
5. Di mana website akan di-host untuk uji (lokal jaringan sekolah, VPS, atau hosting kampus)?
6. Apakah diperlukan perspektif Islami (misalnya muhasabah) sebagai modul tambahan sesuai identitas prodi?
7. Siapa yang memverifikasi rujukan layanan darurat sebelum rilis?
