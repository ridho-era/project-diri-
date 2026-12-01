# Tahap 7 — Cakupan Matriks RBAC dan Isolasi Kepemilikan

Dokumen ini menjelaskan tes regresi tambahan pada `apps/dashboard/test_rbac_matrix.py`. Tes ini melengkapi, bukan menggantikan, `docs/TAHAP_7_CHECKLIST_UJI_DAN_UMPAN_BALIK.md`.

## Cakupan otomatis tambahan

1. **Route khusus Siswa** — Guru BK dan Admin harus menerima 404 pada route jurnal, permintaan bantuan, profil, dan dashboard siswa.
2. **Route khusus Guru BK** — Siswa dan Admin harus menerima 404 pada route kelas, siswa di kelas, jurnal dibagikan, permintaan bantuan, ringkasan, audit, dan observasi Guru BK.
3. **Route khusus Admin** — Siswa dan Guru BK harus menerima 404 pada route pengelolaan akun, kelas global, pengaturan, audit, umpan balik, observasi, dan retensi.
4. **Route pengelolaan konten bersama** — hanya Guru BK dan Admin yang dapat mengaksesnya; Siswa menerima 404.
5. **Isolasi Guru BK lintas kelas** — Guru BK A tidak dapat membuka atau menjalankan operasi pada kelas, siswa, jurnal, dan permintaan bantuan yang dimiliki kelas Guru BK B.
6. **Isolasi Siswa lintas akun** — Siswa A tidak dapat membaca, mengubah, menghapus, atau mengubah status berbagi jurnal dan permintaan bantuan Siswa B.

Semua pengujian memakai data dummy dan tidak mengirim pesan/jurnal ke layanan eksternal.

## Cara menjalankan

```powershell
python manage.py check
python manage.py test apps.dashboard.test_rbac_matrix
python manage.py test
```

Tes ini menegaskan penolakan route dan isolasi objek melalui HTTP. Tes ini tidak menggantikan pemeriksaan manual browser, Network, dan HeidiSQL.

## Batas pembuktian

- Kelulusan tes otomatis tidak membuktikan bahwa sekolah telah memberikan izin uji lapangan.
- Kelulusan tes otomatis tidak menggantikan pengamatan lima tugas pengguna atau pengisian SUS.
- Audit ciphertext tetap perlu diperiksa langsung di database uji dengan kunci enkripsi yang benar.
- Pemeriksaan Mode Latihan harus dilakukan lewat DevTools Network untuk memastikan jawaban tidak dikirim.
