"""
KlinikBulut - Kimlik Doğrulama Şemaları
JWT token request/response ve giriş şemaları.
"""

import uuid
from pydantic import BaseModel, EmailStr, Field


class GirisIstegi(BaseModel):
    """Kullanıcı giriş isteği."""
    eposta: EmailStr = Field(..., description="Kayıtlı e-posta adresi")
    sifre: str = Field(..., min_length=6, description="Kullanıcı şifresi")


class TokenYaniti(BaseModel):
    """JWT token yanıtı."""
    erisim_tokeni: str = Field(..., description="JWT erişim token'ı")
    token_tipi: str = Field(default="bearer", description="Token tipi")


class TokenVerisi(BaseModel):
    """JWT token içindeki veri (payload)."""
    kullanici_id: uuid.UUID = Field(..., description="Kullanıcı UUID")
    klinik_id: uuid.UUID = Field(..., description="Klinik UUID")
    rol: str = Field(..., description="Kullanıcı rolü")
    eposta: str = Field(..., description="Kullanıcı e-postası")
