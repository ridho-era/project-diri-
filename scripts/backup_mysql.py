"""Buat dump MySQL DIRI+ terenkripsi Fernet dengan retensi 30 hari."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from cryptography.fernet import Fernet
from decouple import AutoConfig


PROJECT_ROOT = Path(__file__).resolve().parent.parent
config = AutoConfig(search_path=str(PROJECT_ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description="Backup database DIRI+ ke file Fernet terenkripsi.")
    parser.add_argument("--mysqldump", default=os.environ.get("MYSQLDUMP_EXE") or shutil.which("mysqldump") or shutil.which("mariadb-dump"))
    parser.add_argument("--output-dir", default=str(PROJECT_ROOT.parent / "diri_plus_backups"))
    parser.add_argument("--retention-days", type=int, default=30)
    args = parser.parse_args()

    if not args.mysqldump:
        parser.error("Tentukan --mysqldump atau environment variable MYSQLDUMP_EXE.")
    mysqldump = Path(args.mysqldump)
    if not mysqldump.is_file():
        parser.error(f"mysqldump tidak ditemukan: {mysqldump}")

    # AutoConfig membaca environment Railway terlebih dahulu, lalu .env lokal jika tersedia.
    backup_key = config("BACKUP_ENCRYPTION_KEY", default="")
    field_key = config("FIELD_ENCRYPTION_KEY", default="")
    if not backup_key:
        parser.error("Isi BACKUP_ENCRYPTION_KEY di .env atau environment Windows.")
    try:
        fernet = Fernet(backup_key.encode("ascii"))
    except (ValueError, TypeError, UnicodeEncodeError):
        parser.error("BACKUP_ENCRYPTION_KEY bukan kunci Fernet yang valid.")
    if not field_key or backup_key == field_key:
        parser.error("BACKUP_ENCRYPTION_KEY wajib tersedia dan harus berbeda dari FIELD_ENCRYPTION_KEY.")

    db_name = config("DB_NAME", default="diri_plus")
    db_user = config("DB_USER", default="root")
    db_password = config("DB_PASSWORD", default="")
    db_host = config("DB_HOST", default="127.0.0.1")
    db_port = config("DB_PORT", default="3306")

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S_%f")
    output_file = output_dir / f"{db_name}_{stamp}.sql.fernet"

    child_env = os.environ.copy()
    # Jangan mewarisi MYSQL_PWD yang mungkin tersisa dari proses shell lain.
    child_env.pop("MYSQL_PWD", None)
    if db_password:
        child_env["MYSQL_PWD"] = db_password

    command = [
        str(mysqldump),
        "--host", db_host,
        "--port", str(db_port),
        "--user", db_user,
        "--default-character-set=utf8mb4",
        "--single-transaction",
        "--routines",
        "--triggers",
        "--events",
        "--no-tablespaces",
        db_name,
    ]

    try:
        # Dump ditampung di memori proses, lalu langsung dienkripsi. Tidak ada
        # berkas SQL sementara tanpa enkripsi yang ditulis ke disk.
        completed = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=child_env,
            check=False,
        )
        if completed.returncode != 0:
            error = completed.stderr.decode("utf-8", errors="replace")
            raise RuntimeError(f"mysqldump gagal (kode {completed.returncode}):\n{error}")

        plaintext = completed.stdout
        if not plaintext:
            raise RuntimeError("Dump kosong; backup terenkripsi tidak dibuat.")
        encrypted = fernet.encrypt(plaintext)
        temporary_file = output_file.with_suffix(output_file.suffix + ".part")
        temporary_file.write_bytes(encrypted)
        temporary_file.replace(output_file)

        cutoff = datetime.now().astimezone() - timedelta(days=max(1, args.retention_days))
        removed = 0
        for old_file in output_dir.glob(f"{db_name}_*.sql.fernet"):
            if old_file == output_file:
                continue
            if datetime.fromtimestamp(old_file.stat().st_mtime).astimezone() < cutoff:
                old_file.unlink(missing_ok=True)
                removed += 1

        print(f"Backup berhasil: {output_file}")
        print(f"Rotasi selesai: {removed} file backup lama dihapus.")
        return 0
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Backup gagal: {exc}", file=sys.stderr)
        output_file.unlink(missing_ok=True)
        output_file.with_suffix(output_file.suffix + ".part").unlink(missing_ok=True)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
