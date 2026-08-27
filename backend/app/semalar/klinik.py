"""
KlinikBulut - Klinik Şemaları
Klinik CRUD işlemleri için Pydantic v2 doğrulama şemaları.
"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ── Oluşturma ─────────────────────────────────────────────────────
class KlinikOlustur(BaseModel):
    """Yeni klinik kaydı oluşturma isteği."""
    hastane_kodu: str = Field(
        ..., min_length=3, max_length=50,
        description="Benzersiz hastane/klinik kodu",
        examples=["KLINIK_101"],
    )
    ana_sifre: str = Field(
        ..., min_length=6,
        description="Klinik admin (master) şifresi",
    )
    klinik_adi: str = Field(
        ..., min_length=2, max_length=255,
        description="Klinik veya muayenehane adı",
        examples=["Dr. Ayşe Yılmaz Nöroloji Kliniği"],
    )
    brans: str = Field(
        ..., min_length=2, max_length=100,
        description="Ana branş",
        examples=["Nöroloji"],
    )
    telefon: Optional[str] = Field(
        None, max_length=20,
        description="İletişim telefon numarası",
        examples=["0212 555 1234"],
    )
    eposta: Optional[EmailStr] = Field(
        None,
        description="İletişim e-posta adresi",
        examples=["info@klinik.com"],
    )


# ── Güncelleme ────────────────────────────────────────────────────
class KlinikGuncelle(BaseModel):
    """Klinik bilgilerini güncelleme isteği. Yalnızca gönderilen alanlar güncellenir."""
    klinik_adi: Optional[str] = Field(None, min_length=2, max_length=255)
    brans: Optional[str] = Field(None, min_length=2, max_length=100)
    telefon: Optional[str] = Field(None, max_length=20)
    eposta: Optional[EmailStr] = None
    durum: Optional[str] = Field(None, pattern="^(aktif|pasif|askida)$")
    abonelik_bitis_tarihi: Optional[datetime] = None


# ── Yanıt ─────────────────────────────────────────────────────────
class KlinikYanit(BaseModel):
    """Klinik bilgileri yanıtı."""
    id: uuid.UUID
    hastane_kodu: str
    klinik_adi: str
    brans: str
    telefon: Optional[str] = None
    eposta: Optional[str] = None
    durum: str
    abonelik_bitis_tarihi: Optional[datetime] = None
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}
