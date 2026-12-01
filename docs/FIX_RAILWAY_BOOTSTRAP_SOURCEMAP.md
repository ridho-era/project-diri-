# Fix WhiteNoise Bootstrap source map reference

## Penyebab
`static/vendor/bootstrap/css/bootstrap.min.css` memiliki komentar `sourceMappingURL=bootstrap.min.css.map`, tetapi file `.map` tidak tersedia. Saat `collectstatic` berjalan dengan `CompressedManifestStaticFilesStorage`, WhiteNoise mencari file tersebut dan menghentikan proses.

## Perbaikan
Komentar source-map di akhir CSS dihapus. Ini tidak mengubah aturan CSS atau tampilan Bootstrap; hanya menghapus petunjuk untuk file peta sumber pengembangan.

## Pemasangan
Ekstrak patch ke root proyek `D:\laragon\www\diri+` dan izinkan penggantian file. Kemudian jalankan:

```powershell
git add static/vendor/bootstrap/css/bootstrap.min.css
git diff --cached --stat
git commit -m "fix: remove missing Bootstrap source map reference"
git push origin main
```

Sesudah Railway selesai build, cek log `collectstatic`. Jangan mengubah `DEBUG`, storage backend, atau menonaktifkan manifest hanya untuk melewati error ini.
