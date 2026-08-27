"""
KlinikBulut - Ana Uygulama (FastAPI)
Uygulamanın giriş noktası: CORS, yaşam döngüsü ve router yapılandırması.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.yapilandirma import ayarlar
from app.veritabani.baglanti import motor

# Tüm modelleri import et - metadata'nın oluşması için gerekli
import app.modeller  # noqa: F401


@asynccontextmanager
async def yasam_dongusu(uygulama: FastAPI):
    """
    Uygulama yaşam döngüsü yöneticisi.
    Başlangıçta veritabanı bağlantısını doğrular,
    kapanışta motor bağlantılarını temizler.
    """
    # Başlangıç: Veritabanı bağlantı kontrolü
    print("🏥 KlinikBulut başlatılıyor...")
    print("📦 Veritabanı bağlantısı kontrol ediliyor...")

    try:
        async with motor.begin() as baglanti:
            await baglanti.execute(text("SELECT 1"))
        print("✅ Veritabanı bağlantısı başarılı!")
    except Exception as hata:
        print(f"❌ Veritabanı bağlantı hatası: {hata}")
        print("⚠️  Uygulama veritabanı olmadan başlatılıyor...")

    yield

    # Kapanış: Bağlantı havuzunu temizle
    print("🔒 KlinikBulut kapatılıyor... Bağlantı havuzu temizleniyor.")
    await motor.dispose()


# ── FastAPI Uygulama Oluşturma ────────────────────────────────────
uygulama = FastAPI(
    title=ayarlar.UYGULAMA_ADI,
    description=(
        "Özel muayenehaneler, klinikler ve hekimler için "
        "modern, multi-tenant muayenehane yönetim ve dinamik anamnez sistemi."
    ),
    version=ayarlar.UYGULAMA_VERSIYON,
    lifespan=yasam_dongusu,
    docs_url="/api/dokumantasyon",
    redoc_url="/api/referans",
    openapi_url="/api/openapi.json",
)

# ── CORS Middleware ───────────────────────────────────────────────
uygulama.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:8001",
        "http://127.0.0.1:8001",
    ],
    allow_origin_regex=r"https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Router'ları Kaydet ────────────────────────────────────────────
from app.api import tum_routerlar  # noqa: E402

for router in tum_routerlar:
    uygulama.include_router(router)


# ── Sağlık Kontrolü Endpoint'i ───────────────────────────────────
@uygulama.get(
    "/api/saglik",
    tags=["Sistem"],
    summary="Sistem sağlık kontrolü",
)
async def saglik_kontrolu():
    """Sistemin çalışır durumda olduğunu doğrulayan basit bir endpoint."""
    return {
        "durum": "calisiyor",
        "uygulama": ayarlar.UYGULAMA_ADI,
        "versiyon": ayarlar.UYGULAMA_VERSIYON,
    }
