"""
KlinikBulut - Hasta Şemaları
Hasta CRUD işlemleri için Pydantic v2 doğrulama şemaları.
"""

import uuid
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ── Oluşturma ─────────────────────────────────────────────────────
class HastaOlustur(BaseModel):
    """Yeni hasta kaydı oluşturma isteği."""
    ad: str = Field(
        ..., min_length=1, max_length=100,
        description="Hasta adı",
        examples=["Fatma"],
    )
    soyad: str = Field(
        ..., min_length=1, max_length=100,
        description="Hasta soyadı",
        examples=["Kaya"],
    )
    kimlik_no: str = Field(
        ..., min_length=11, max_length=11,
        description="TC Kimlik Numarası (11 hane)",
        examples=["12345678901"],
    )
    telefon: Optional[str] = Field(
        None, max_length=20,
        description="Hasta telefon numarası",
        examples=["0532 111 2233"],
    )
    dogum_tarihi: Optional[date] = Field(
        None,
        description="Doğum tarihi",
        examples=["1985-03-15"],
    )
    cinsiyet: Optional[str] = Field(
        None, max_length=10,
        description="Cinsiyet",
        examples=["kadin"],
    )
    alerjiler: Optional[str] = Field(
        None,
        description="Bilinen alerjiler",
        examples=["Penisilin, Aspirin"],
    )
    kronik_hastaliklar: Optional[str] = Field(
        None,
        description="Kronik hastalıklar",
        examples=["Hipertansiyon, Diyabet Tip 2"],
    )

    @field_validator("kimlik_no")
    @classmethod
    def kimlik_no_dogrula(cls, deger: str) -> str:
        """TC Kimlik numarasının yalnızca rakamlardan oluştuğunu doğrular."""
        if not deger.isdigit():
            raise ValueError("TC Kimlik numarası yalnızca rakamlardan oluşmalıdır")
        if deger[0] == "0":
            raise ValueError("TC Kimlik numarası 0 ile başlayamaz")
        return deger


# ── Güncelleme ────────────────────────────────────────────────────
class HastaGuncelle(BaseModel):
    """Hasta bilgilerini güncelleme isteği."""
    ad: Optional[str] = Field(None, min_length=1, max_length=100)
    soyad: Optional[str] = Field(None, min_length=1, max_length=100)
    telefon: Optional[str] = Field(None, max_length=20)
    dogum_tarihi: Optional[date] = None
    cinsiyet: Optional[str] = Field(None, max_length=10)
    alerjiler: Optional[str] = None
    kronik_hastaliklar: Optional[str] = None


# ── Yanıt ─────────────────────────────────────────────────────────
class HastaYanit(BaseModel):
    """Hasta bilgileri yanıtı."""
    id: uuid.UUID
    klinik_id: uuid.UUID
    ad: str
    soyad: str
    kimlik_no: str
    telefon: Optional[str] = None
    dogum_tarihi: Optional[date] = None
    cinsiyet: Optional[str] = None
    alerjiler: Optional[str] = None
    kronik_hastaliklar: Optional[str] = None
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}


class HastaListeYanit(BaseModel):
    """Hasta listesi yanıtı (sayfalama destekli)."""
    toplam: int = Field(..., description="Toplam hasta sayısı")
    hastalar: list[HastaYanit] = Field(default_factory=list)
