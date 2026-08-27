"""
KlinikBulut - Muayene (Protokol) Modeli
Hasta muayene kaydı: dinamik anamnez formu yanıtları (JSON),
ICD-10 tanı kodu ve hekim serbest notları.
"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, Index, String, Text, DateTime, func, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel


class Muayene(TemelModel):
    """
    Muayene (protokol) tablosu.
    Her muayene bir hastaya, hekime ve anamnez şablonuna bağlıdır.
    form_verisi JSON alanı, şablondaki alanlara verilen dinamik yanıtları saklar.

    Örnek form_verisi:
    {
        "bas_agrisi_suresi": "1-4 hafta",
        "agrinin_siddeti": 7,
        "ek_notlar": "Hasta migren öyküsü bildiriyor."
    }
    """

    __tablename__ = "muayeneler"

    # ── Tablo Kısıtlamaları ve İndeksler ──────────────────────────
    __table_args__ = (
        Index(
            "ix_muayene_form_verisi_gin",
            "form_verisi",
            postgresql_using="gin",
        ),
        {"comment": "Hasta muayene kayıtları tablosu"},
    )

    # ── Birincil Anahtar ──────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz muayene kimliği",
    )

    # ── Klinik İlişkisi (Tenant) ─────────────────────────────────
    klinik_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("klinikler.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Bağlı olduğu klinik (tenant izolasyonu)",
    )

    # ── Hasta, Hekim ve Randevu İlişkileri ────────────────────────
    hasta_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hastalar.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Muayene edilen hasta",
    )
    hekim_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("kullanicilar.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Muayeneyi yapan hekim",
    )
    randevu_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("randevular.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="İlişkili randevu (opsiyonel - acil muayenelerde NULL)",
    )
    oda_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("odalar.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="Muayenenin gerçekleştiği oda (opsiyonel)",
    )

    # ── Anamnez Şablonu ───────────────────────────────────────────
    sablon_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("anamnez_sablonlari.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
        comment="Kullanılan anamnez şablonu",
    )

    # ── Tanı ve Notlar ────────────────────────────────────────────
    tani_kodu_icd10: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        index=True,
        comment="ICD-10 tanı kodu (ör: G43.9 - Migren)",
    )
    hekim_notu: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Hekimin serbest metin notu",
    )

    # ── Dinamik Form Yanıtları (JSON) ────────────────────────────
    form_verisi: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
        server_default="{}",
        comment="Anamnez formuna verilen dinamik yanıtlar",
    )

    kilitli_mi: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default="false",
        comment="Muayene tamamlandıktan sonra güncellenmeyi engeller"
    )

    # ── Zaman Damgası ─────────────────────────────────────────────
    olusturma_tarihi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="Muayene kayıt tarihi",
    )

    # ── İlişkiler (Relationships) ─────────────────────────────────
    klinik: Mapped["Klinik"] = relationship(
        "Klinik",
        back_populates="muayeneler",
    )
    hasta: Mapped["Hasta"] = relationship(
        "Hasta",
        back_populates="muayeneler",
    )
    hekim: Mapped["Kullanici"] = relationship(
        "Kullanici",
        back_populates="hekim_muayeneleri",
        foreign_keys=[hekim_id],
    )
    randevu: Mapped[Optional["Randevu"]] = relationship(
        "Randevu",
        back_populates="muayene",
        foreign_keys=[randevu_id],
    )
    oda: Mapped[Optional["Oda"]] = relationship(
        "Oda",
        back_populates="muayeneler",
    )
    sablon: Mapped["AnamnezSablonu"] = relationship(
        "AnamnezSablonu",
        back_populates="muayeneler",
    )

    def __repr__(self) -> str:
        return (
            f"<Muayene(id={self.id}, hasta={self.hasta_id}, "
            f"hekim={self.hekim_id}, tani='{self.tani_kodu_icd10}')>"
        )
