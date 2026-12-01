"""Fallback driver MySQL untuk Windows apabila mysqlclient tidak tersedia."""

try:
    import MySQLdb  # noqa: F401
except ImportError:
    try:
        import pymysql
    except ImportError:
        # SQLite dan perintah non-DB tetap dapat mengimpor paket config.
        # Untuk MySQL, pasang mysqlclient atau PyMySQL sesuai README.
        pass
    else:
        pymysql.install_as_MySQLdb()
