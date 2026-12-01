"""Pulihkan database DIRI+ dari backup Fernet (hati-hati: menimpa isi tabel)."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from decouple import AutoConfig


PROJECT_ROOT = Path(__file__).resolve().parent.parent
config = AutoConfig(search_path=str(PROJECT_ROOT))


def main() -> int:
    parser = argparse.ArgumentParser(description="Restore backup MySQL DIRI+ terenkripsi.")
    parser.add_argument("backup_file", help="Path file .sql.fernet")
    parser.add_argument("--mysql", default=os.environ.get("MYSQL_EXE") or shutil.which("mysql") or shutil.which("mariadb"))
    parser.add_argument("--confirm", action="store_true", help="Wajib untuk menjalankan restore yang mengubah database.")
    args = parser.parse_args()

    if not args.confirm:
        parser.error("Restore akan mengganti data database target. Ulangi dengan --confirm setelah memeriksa target.")
    if not args.mysql:
        parser.error("Tentukan --mysql atau environment variable MYSQL_EXE.")
    mysql = Path(args.mysql)
    if not mysql.is_file():
        parser.error(f"mysql.exe tidak ditemukan: {mysql}")
    backup_file = Path(args.backup_file).expanduser().resolve()
    if not backup_file.is_file():
        parser.error(f"File backup tidak ditemukan: {backup_file}")

    # AutoConfig membaca environment Railway terlebih dahulu, lalu .env lokal jika tersedia.
    backup_key = config("BACKUP_ENCRYPTION_KEY", default="")
    field_key = config("FIELD_ENCRYPTION_KEY", default="")
    if not backup_key:
        parser.error("Isi BACKUP_ENCRYPTION_KEY di .env atau environment Windows.")
    if not field_key or backup_key == field_key:
        parser.error("BACKUP_ENCRYPTION_KEY wajib tersedia dan berbeda dari FIELD_ENCRYPTION_KEY.")
    try:
        fernet = Fernet(backup_key.encode("ascii"))
        plaintext = fernet.decrypt(backup_file.read_bytes())
    except (ValueError, TypeError, UnicodeEncodeError, InvalidToken, OSError):
        parser.error("File backup tidak dapat didekripsi. Periksa kunci dan file backup.")
    db_name = config("DB_NAME", default="diri_plus")
    db_user = config("DB_USER", default="root")
    db_password = config("DB_PASSWORD", default="")
    db_host = config("DB_HOST", default="127.0.0.1")
    db_port = config("DB_PORT", default="3306")

    child_env = os.environ.copy()
    # Jangan mewarisi MYSQL_PWD yang mungkin tersisa dari proses shell lain.
    child_env.pop("MYSQL_PWD", None)
    if db_password:
        child_env["MYSQL_PWD"] = db_password

    try:
        # SQL hasil dekripsi hanya dialirkan melalui stdin proses mysql; tidak
        # ditulis sebagai berkas sementara tanpa enkripsi ke disk.
        command = [str(mysql), "--host", db_host, "--port", str(db_port), "--user", db_user, db_name]
        completed = subprocess.run(
            command,
            input=plaintext,
            stderr=subprocess.PIPE,
            env=child_env,
            check=False,
        )
        if completed.returncode != 0:
            error = completed.stderr.decode("utf-8", errors="replace")
            raise RuntimeError(f"Restore gagal (kode {completed.returncode}):\n{error}")
        print(f"Restore selesai ke database: {db_name}")
        return 0
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        print(f"Restore gagal: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
