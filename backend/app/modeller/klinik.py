"""
KlinikBulut - Klinik Modeli
Multi-tenant yapının temel birimi: her klinik izole bir kiracıdır (tenant).
"""

import uuid
import enum
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING

from sqlalchemy import String, DateTime, Enum, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel

class KlinikDurumu(str, enum.Enum):
    aktif = "aktif"
    pasif = "pasif"
    askida = "askida"



class Klinik(TemelModel):
    """
    Klinik/Muayenehane tablosu.
    Sistemdeki her klinik bağımsız bir kiracıdır (tenant).
    Tüm alt veriler (hastalar, kullanıcılar, randevular vb.) klinik_id ile izole edilir.
    """

    __tablename__ = "klinikler"

    # ── Birincil Anahtar ──────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz klinik kimliği",
    )

    # ── Klinik Bilgileri ──────────────────────────────────────────
    hastane_kodu: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        unique=True,
        index=True,
        comment="Benzersiz hastane/klinik kodu (örn: KLINIK_101)",
    )
    klinik_adi: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Klinik veya muayenehane adı",
    )
    brans: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Ana branş (ör: Nöroloji, Psikoloji, Genel Cerrahi)",
    )
    telefon: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        comment="İletişim telefon numarası",
    )
    eposta: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        comment="İletişim e-posta adresi",
    )

    # ── Abonelik ve Durum ─────────────────────────────────────────
    durum: Mapped[KlinikDurumu] = mapped_column(
        Enum(KlinikDurumu, name="klinik_durumu", create_type=True),
        default=KlinikDurumu.aktif,
        nullable=False,
        comment="Kliniğin genel abonelik/kullanım durumu"
    )
    abonelik_bitis_tarihi: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Abonelik geçerlilik bitiş tarihi"
    )

    # ── Zaman Damgası ─────────────────────────────────────────────
    olusturma_tarihi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="Kayıt oluşturma tarihi",
    )

    # ── İlişkiler (Relationships) ─────────────────────────────────
    kullanicilar: Mapped[List["Kullanici"]] = relationship(
        "Kullanici",
        back_populates="klinik",
        lazy="selectin",
    )
    odalar: Mapped[List["Oda"]] = relationship(
        "Oda",
        back_populates="klinik",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    hastalar: Mapped[List["Hasta"]] = relationship(
        "Hasta",
        back_populates="klinik",
        lazy="selectin",
    )
    anamnez_sablonlari: Mapped[List["AnamnezSablonu"]] = relationship(
        "AnamnezSablonu",
        back_populates="klinik",
        lazy="selectin",
    )
    randevular: Mapped[List["Randevu"]] = relationship(
        "Randevu",
        back_populates="klinik",
        lazy="selectin",
    )
    muayeneler: Mapped[List["Muayene"]] = relationship(
        "Muayene",
        back_populates="klinik",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Klinik(id={self.id}, ad='{self.klinik_adi}', brans='{self.brans}')>"
