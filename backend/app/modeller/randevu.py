"""
KlinikBulut - Randevu Modeli
Hekim ve asistan için günlük/haftalık randevu takibi.
"""

import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Enum, ForeignKey, Text, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel


class RandevuDurumu(str, enum.Enum):
    """Randevu durum seçenekleri."""
    bekliyor = "bekliyor"
    geldi = "geldi"
    iptal = "iptal"
    tamamlandi = "tamamlandi"


class Randevu(TemelModel):
    """
    Randevu tablosu.
    Hasta-hekim randevularını ve durumlarını takip eder.
    Klinik bazlı izolasyon sağlanır.
    """

    __tablename__ = "randevular"

    # ── Birincil Anahtar ──────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz randevu kimliği",
    )

    # ── Klinik İlişkisi (Tenant) ─────────────────────────────────
    klinik_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("klinikler.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Bağlı olduğu klinik (tenant izolasyonu)",
    )

    # ── Hasta ve Hekim İlişkileri ─────────────────────────────────
    hasta_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hastalar.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Randevu sahibi hasta",
    )
    hekim_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("kullanicilar.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Atanan hekim",
    )

    # ── Randevu Bilgileri ─────────────────────────────────────────
    randevu_tarihi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
        comment="Randevu tarih ve saati",
    )
    durum: Mapped[RandevuDurumu] = mapped_column(
        Enum(RandevuDurumu, name="randevu_durumu", create_type=True),
        default=RandevuDurumu.bekliyor,
        server_default="bekliyor",
        nullable=False,
        comment="Randevu durumu: bekliyor, geldi, iptal, tamamlandi",
    )
    notlar: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Randevuya ait opsiyonel notlar",
    )

    # ── Zaman Damgası ─────────────────────────────────────────────
    olusturma_tarihi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="Kayıt oluşturma tarihi",
    )

    # ── İlişkiler (Relationships) ─────────────────────────────────
    klinik: Mapped["Klinik"] = relationship(
        "Klinik",
        back_populates="randevular",
    )
    hasta: Mapped["Hasta"] = relationship(
        "Hasta",
        back_populates="randevular",
    )
    hekim: Mapped["Kullanici"] = relationship(
        "Kullanici",
        back_populates="hekim_randevulari",
        foreign_keys=[hekim_id],
    )
    muayene: Mapped[Optional["Muayene"]] = relationship(
        "Muayene",
        back_populates="randevu",
        uselist=False,
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return (
            f"<Randevu(id={self.id}, hasta={self.hasta_id}, "
            f"hekim={self.hekim_id}, tarih={self.randevu_tarihi}, durum='{self.durum.value}')>"
        )
