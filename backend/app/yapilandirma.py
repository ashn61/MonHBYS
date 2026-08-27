"""
KlinikBulut - Uygulama Yapılandırması
Ortam değişkenlerinden okunan merkezi ayarlar.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Ayarlar(BaseSettings):
    """
    Uygulama genelinde kullanılan yapılandırma ayarları.
    Ortam değişkenleri veya .env dosyasından otomatik okunur.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Veritabanı ──────────────────────────────────────────────
    VERITABANI_URL: str = "sqlite+aiosqlite:///./klinikbulut.db"

    # ── JWT Kimlik Doğrulama ────────────────────────────────────
    JWT_GIZLI_ANAHTAR: str = "super-gizli-anahtar-uretimde-degistirin"
    JWT_ALGORITMA: str = "HS256"
    JWT_SURE_DAKIKA: int = 60

    # ── Uygulama ────────────────────────────────────────────────
    UYGULAMA_ADI: str = "KlinikBulut"
    UYGULAMA_VERSIYON: str = "0.1.0"
    DEBUG: bool = True


# Tekil (singleton) ayarlar nesnesi
ayarlar = Ayarlar()
