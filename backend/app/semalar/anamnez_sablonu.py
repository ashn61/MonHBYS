"""
KlinikBulut - Anamnez Şablonu Şemaları
Dinamik JSONB form şeması doğrulaması dahil.
"""

import uuid
from datetime import datetime
from typing import Optional, List, Any

from pydantic import BaseModel, Field, field_validator


# ── JSONB Alan Tanımı ─────────────────────────────────────────────
class FormAlani(BaseModel):
    """
    Anamnez formundaki tek bir alan tanımı.
    Bu yapı sablon_semasi JSONB içindeki her alan elemanını doğrular.
    """
    alan_adi: str = Field(
        ..., min_length=1, max_length=100,
        description="Alanın programatik adı (form_verisi'ndeki anahtar)",
        examples=["bas_agrisi_suresi"],
    )
    etiket: str = Field(
        ..., min_length=1, max_length=500,
        description="Kullanıcıya gösterilecek etiket/soru metni",
        examples=["Baş ağrısı ne kadar süredir devam ediyor?"],
    )
    tip: str = Field(
        ...,
        description="Alan tipi",
        examples=["select"],
        pattern="^(text|textarea|number|select|multiselect|checkbox|radio|date|slider)$",
    )
    zorunlu: bool = Field(
        default=False,
        description="Alanın doldurulması zorunlu mu?",
    )
    secenekler: Optional[List[str]] = Field(
        None,
        description="select, multiselect ve radio tipleri için seçenek listesi",
        examples=[["1 haftadan az", "1-4 hafta", "1 aydan fazla"]],
    )
    varsayilan: Optional[Any] = Field(
        None,
        description="Alanın varsayılan değeri",
    )
    min: Optional[float] = Field(
        None,
        description="number ve slider tipleri için minimum değer",
    )
    max: Optional[float] = Field(
        None,
        description="number ve slider tipleri için maksimum değer",
    )
    aciklama: Optional[str] = Field(
        None, max_length=500,
        description="Alan için yardımcı açıklama metni",
    )

    @field_validator("secenekler")
    @classmethod
    def secenekleri_dogrula(cls, deger, info):
        """select, multiselect ve radio tiplerinde seçenek zorunlu."""
        tip = info.data.get("tip")
        if tip in ("select", "multiselect", "radio") and (deger is None or len(deger) == 0):
            raise ValueError(
                f"'{tip}' tipindeki alanlar için en az bir seçenek gereklidir"
            )
        return deger


class SablonSemasi(BaseModel):
    """
    Anamnez şablonunun kök JSONB yapısı.
    Tüm form alanlarını içerir ve doğrular.
    """
    alanlar: List[FormAlani] = Field(
        ..., min_length=1,
        description="Form alan tanımları listesi (en az 1 alan)",
    )

    @field_validator("alanlar")
    @classmethod
    def benzersiz_alan_adlari(cls, alanlar: List[FormAlani]) -> List[FormAlani]:
        """Alan adlarının benzersiz olduğunu doğrular."""
        alan_adlari = [alan.alan_adi for alan in alanlar]
        tekrarlar = set(
            ad for ad in alan_adlari if alan_adlari.count(ad) > 1
        )
        if tekrarlar:
            raise ValueError(
                f"Aşağıdaki alan adları tekrar ediyor: {', '.join(tekrarlar)}"
            )
        return alanlar


# ── Oluşturma ─────────────────────────────────────────────────────
class AnamnezSablonuOlustur(BaseModel):
    """Yeni anamnez şablonu oluşturma isteği."""
    brans: str = Field(
        ..., min_length=2, max_length=100,
        description="Hedef branş",
        examples=["Nöroloji"],
    )
    sablon_adi: str = Field(
        ..., min_length=2, max_length=255,
        description="Şablon başlığı",
        examples=["Nöroloji Genel Anamnez Formu"],
    )
    sablon_semasi: SablonSemasi = Field(
        ...,
        description="Dinamik form alan tanımları",
    )
    klinik_id: Optional[uuid.UUID] = Field(
        None,
        description="NULL ise genel şablon, değilse kliniğe özel",
    )
    hekim_id: Optional[uuid.UUID] = Field(
        None,
        description="NULL ise tüm kliniğe açık şablon, değilse hekime özel",
    )


# ── Güncelleme ────────────────────────────────────────────────────
class AnamnezSablonuGuncelle(BaseModel):
    """Anamnez şablonu güncelleme isteği."""
    sablon_adi: Optional[str] = Field(None, min_length=2, max_length=255)
    sablon_semasi: Optional[SablonSemasi] = None
    aktif_mi: Optional[bool] = None


# ── Yanıt ─────────────────────────────────────────────────────────
class AnamnezSablonuYanit(BaseModel):
    """Anamnez şablonu bilgileri yanıtı."""
    id: uuid.UUID
    klinik_id: Optional[uuid.UUID] = None
    hekim_id: Optional[uuid.UUID] = None
    brans: str
    sablon_adi: str
    sablon_semasi: dict
    versiyon: int
    aktif_mi: bool
    olusturma_tarihi: datetime

    model_config = {"from_attributes": True}
