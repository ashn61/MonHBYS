FROM python:3.12-slim

# Sistem bağımlılıklarını kur
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Çalışma dizinini ayarla
WORKDIR /uygulama

# Bağımlılıkları önce kopyala (Docker katman önbelleği için)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Uygulama kodunu kopyala
COPY . .

# Uvicorn ile başlat
EXPOSE 8000
CMD ["uvicorn", "app.ana_uygulama:uygulama", "--host", "0.0.0.0", "--port", "8000"]
