# Image produksi DIRI+ untuk Railway (Django + mysqlclient + klien backup MySQL).
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8000

WORKDIR /app

# mysqlclient memerlukan header/library MySQL; mariadb-client menyediakan
# mariadb-dump/mariadb untuk skrip backup dan restore.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       build-essential pkg-config default-libmysqlclient-dev mariadb-client \
    && rm -rf /var/lib/apt/lists/*

# requirements-production.txt meng-include requirements.txt melalui:
# -r requirements.txt. Keduanya harus tersedia di /app sebelum pip install.
COPY requirements.txt ./requirements.txt
COPY requirements-production.txt ./requirements-production.txt
RUN python -m pip install --upgrade pip \
    && python -m pip install -r requirements-production.txt

COPY . .
RUN mkdir -p /app/staticfiles \
    && useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /app

USER appuser
EXPOSE 8000

# Railway menyediakan PORT. collectstatic dilakukan saat container mulai,
# bukan saat pre-deploy karena pre-deploy berjalan pada container terpisah.
CMD ["sh", "-c", "python manage.py collectstatic --noinput && exec gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers 2 --timeout 60 --access-logfile - --error-logfile -"]
