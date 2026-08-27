"""
KlinikBulut - Kullanıcı Şemaları
Kullanıcı kayıt, güncelleme ve yanıt şemaları.
"""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# ── Oluşturma (Kayıt) ────────────────────────────────────────────
class KullaniciOlustur(BaseModel):
    """Yeni kullanıcı kaydı oluşturma isteği."""
    ad_soyad: str = Field(
        ..., min_length=2, max_length=255,
        description="Kullanıcının ad ve soyadı",
        examples=["Dr. Mehmet Öztürk"],
    )
    kullanici_adi: Optional[str] = Field(
        None, min_length=3, max_length=255,
        description="Giriş için e-posta yerine kullanılabilecek kullanıcı adı (örn: hastane kodu)",
    )
    eposta: Optional[EmailStr] = Field(
        None,
        description="Giriş için kullanılacak e-posta",
        examples=["mehmet@klinik.com"],
    )
    sifre: str = Field(
        ..., min_length=6, max_length=128,
        description="Kullanıcı şifresi (en az 6 karakter)",
    )
    rol: str = Field(
        ...,
        description="Kullanıcı rolü",
        examples=["doktor"],
        pattern="^(super_admin|klinik_admin|doktor|sekreter)$",
    )


# ── Güncelleme ────────────────────────────────────────────────────
class KullaniciGuncelle(BaseModel):
    """Kullanıcı bilgilerini güncelleme isteği."""
    ad_soyad: Optional[str] = Field(None, min_length=2, max_length=255)
    kullanici_adi: Optional[str] = Field(None, min_length=3, max_length=255)
    eposta: Optional[EmailStr] = None
    rol: Optional[str] = Field(
        None, pattern="^(super_admin|klinik_admin|doktor|sekreter)$"
    )
    aktif_mi: Optional[bool] = None


# ── Yanıt ─────────────────────────────────────────────────────────
class KullaniciYanit(BaseModel):
    """Kullanıcı bilgileri yanıtı (şifre hash dahil değil)."""
    id: uuid.UUID
    klinik_id: Optional[uuid.UUID]
    ad_soyad: str
    kullanici_adi: Optional[str] = None
    eposta: Optional[str] = None
    rol: str
    aktif_mi: bool
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}
