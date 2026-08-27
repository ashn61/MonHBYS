"""
KlinikBulut - Oda (Poliklinik) Şemaları
"""

import uuid
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


# ── Oluşturma ─────────────────────────────────────────────────────
class OdaOlustur(BaseModel):
    oda_kodu_adi: str = Field(
        ..., min_length=2, max_length=255,
        description="Oda adı veya kodu (örn: Oda 101 - Lazer)",
    )
    aciklama: Optional[str] = Field(
        None,
        description="Oda hakkında ek bilgi",
    )
    aktif_mi: Optional[bool] = True


# ── Güncelleme ────────────────────────────────────────────────────
class OdaGuncelle(BaseModel):
    oda_kodu_adi: Optional[str] = Field(None, min_length=2, max_length=255)
    aciklama: Optional[str] = None
    aktif_mi: Optional[bool] = None


# ── Doktor Ata ────────────────────────────────────────────────────
class OdaDoktorAta(BaseModel):
    doktor_idleri: List[uuid.UUID] = Field(
        ...,
        description="Odaya atanacak hekimlerin ID listesi"
    )


# ── Yanıt ─────────────────────────────────────────────────────────
class OdaYanit(BaseModel):
    id: uuid.UUID
    klinik_id: uuid.UUID
    oda_kodu_adi: str
    aciklama: Optional[str] = None
    aktif_mi: bool
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}
