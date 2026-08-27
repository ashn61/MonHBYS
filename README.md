# 🏥 KlinikBulut

**Muayenehane Yönetim ve Dinamik Anamnez Sistemi**

Özel muayenehaneler, klinikler ve hekimler için modern, multi-tenant (çok kiracılı) Mikro SaaS platformu.

---

## 🚀 Teknoloji Yığını

| Katman | Teknoloji |
|--------|-----------|
| **Backend** | Python, FastAPI, SQLAlchemy (Async), Alembic, Pydantic v2 |
| **Frontend** | Next.js 14+, TypeScript, Tailwind CSS, shadcn/ui |
| **Veritabanı** | PostgreSQL 16 (JSONB + GIN indeks) |
| **Kimlik Doğrulama** | JWT tabanlı (hekim, asistan, yönetici rolleri) |
| **Altyapı** | Docker, Docker Compose |

---

## 📦 Hızlı Başlangıç

### 1. Ortam Değişkenlerini Ayarla

```bash
cp backend/.env.ornek backend/.env
# .env dosyasındaki değerleri ihtiyacınıza göre düzenleyin
```

### 2. Docker ile Başlat

```bash
# PostgreSQL ve Backend'i ayağa kaldır
docker-compose up -d

# Logları takip et
docker-compose logs -f backend
```

### 3. Yerel Geliştirme (Docker olmadan)

```bash
# PostgreSQL'in çalıştığından emin olun

# Backend bağımlılıklarını yükle
cd backend
pip install -r requirements.txt

# Alembic migration'larını uygula
alembic upgrade head

# Geliştirme sunucusunu başlat
uvicorn app.ana_uygulama:uygulama --reload --port 8000
```

### 4. API Dokümantasyonu

Sunucu çalışırken:
- **Swagger UI:** [http://localhost:8000/api/dokumantasyon](http://localhost:8000/api/dokumantasyon)
- **ReDoc:** [http://localhost:8000/api/referans](http://localhost:8000/api/referans)

---

## 🗂️ Proje Yapısı

```
MonHBYS/
├── backend/
│   ├── app/
│   │   ├── ana_uygulama.py          # FastAPI giriş noktası
│   │   ├── yapilandirma.py          # Merkezi ayarlar
│   │   ├── veritabani/              # DB bağlantı ve base
│   │   ├── modeller/                # SQLAlchemy modelleri
│   │   ├── semalar/                 # Pydantic şemaları
│   │   └── api/                     # API endpoint'leri
│   ├── alembic/                     # Migration'lar
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                        # Next.js (yakında)
├── docker-compose.yml
└── README.md
```

---

## 📋 Veritabanı Tabloları

| Tablo | Açıklama |
|-------|----------|
| `klinikler` | Multi-tenant klinik/muayenehane kayıtları |
| `kullanicilar` | Hekim, asistan ve yönetici kullanıcılar |
| `hastalar` | Klinik bazlı hasta kayıtları |
| `anamnez_sablonlari` | Dinamik form şablonları (JSONB) |
| `randevular` | Hasta-hekim randevu takibi |
| `muayeneler` | Muayene kayıtları ve dinamik form yanıtları (JSONB) |

---

## 🔑 İsimlendirme Kuralı

Bu projede **tüm veritabanı, API, şema ve fonksiyon isimleri Türkçe** (İngilizce karakterlerle) yazılmıştır.
Bu yaklaşım, sağlık sektörü iş kurallarının doğrudan kod üzerinden anlaşılmasını sağlar.

---

## 📄 Lisans

Bu proje özel bir lisans altındadır. Tüm hakları saklıdır.
