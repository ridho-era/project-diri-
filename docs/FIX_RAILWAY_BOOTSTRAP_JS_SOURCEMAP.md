# Perbaikan Railway: Bootstrap JavaScript source map

## Penyebab

`static/vendor/bootstrap/js/bootstrap.bundle.min.js` berisi komentar akhir `sourceMappingURL=bootstrap.bundle.min.js.map`, tetapi file `.map` tidak tersedia di repository. Saat `collectstatic` berjalan dengan `CompressedManifestStaticFilesStorage`, WhiteNoise mencoba menemukan file tersebut dan menghentikan proses.

## Perbaikan

Hapus hanya komentar `sourceMappingURL` dari file JavaScript minified. File source map hanya dipakai untuk debugging di browser dan tidak diperlukan untuk menjalankan Bootstrap di produksi. Kode Bootstrap lainnya tidak diubah.

Perbaikan ini melengkapi perbaikan sebelumnya pada `static/vendor/bootstrap/css/bootstrap.min.css`.

## Validasi

Setelah mengganti file, jalankan:

```powershell
python manage.py collectstatic --noinput
python manage.py check
python manage.py test
```

Kemudian commit dan push:

```powershell
git add static/vendor/bootstrap/js/bootstrap.bundle.min.js docs/FIX_RAILWAY_BOOTSTRAP_JS_SOURCEMAP.md
git diff --cached --stat
git commit -m "fix: remove missing Bootstrap JS source map reference"
git push origin main
```
