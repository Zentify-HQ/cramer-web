# Gunakan image Python slim agar ukuran kecil dan build cepat
FROM python:3.12-slim

# Set direktori kerja di dalam container
WORKDIR /app

# Salin dan install dependencies lebih dulu (agar memanfaatkan Docker layer cache)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Salin seluruh kode proyek ke container
COPY . .

# Render menyuntikkan environment variable PORT secara otomatis (default 10000)
CMD ["sh", "-c", "gunicorn --bind 0.0.0.0:${PORT:-10000} app:app"]
