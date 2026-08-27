"""
KlinikBulut - Hasta Modeli
Klinik bazlı hasta kayıt ve kişisel bilgi yönetimi.
"""

import uuid
from datetime import date, datetime
from typing import Optional, List

from sqlalchemy import Date, ForeignKey, String, Text, DateTime, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel


class Hasta(TemelModel):
    """
    Hasta tablosu.
    Her hasta bir kliniğe bağlıdır.
    Aynı kimlik numarası farklı kliniklerde kayıt olabilir,
    ancak aynı klinikte mükerrer kayıt composite unique ile engellenir.
    """

    __tablename__ = "hastalar"

    # ── Tablo Kısıtlamaları ───────────────────────────────────────
    __table_args__ = (
        UniqueConstraint(
            "klinik_id", "kimlik_no",
            name="uq_hasta_klinik_kimlik",
        ),
        {"comment": "Hasta kayıtları tablosu"},
    )

    # ── Birincil Anahtar ──────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz hasta kimliği",
    )

    # ── Klinik İlişkisi (Tenant) ─────────────────────────────────
    klinik_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("klinikler.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="Bağlı olduğu klinik (tenant izolasyonu)",
    )

    # ── Kişisel Bilgiler ──────────────────────────────────────────
    ad: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Hasta adı",
    )
    soyad: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        comment="Hasta soyadı",
    )
    kimlik_no: Mapped[str] = mapped_column(
        String(11),
        nullable=False,
        index=True,
        comment="TC Kimlik Numarası (11 hane)",
    )
    telefon: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        comment="Hasta telefon numarası",
    )
    dogum_tarihi: Mapped[Optional[date]] = mapped_column(
        Date,
        nullable=True,
        comment="Doğum tarihi",
    )
    cinsiyet: Mapped[Optional[str]] = mapped_column(
        String(10),
        nullable=True,
        comment="Cinsiyet (erkek, kadin, belirtilmemis)",
    )

    # ── Tıbbi Geçmiş ─────────────────────────────────────────────
    alerjiler: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Bilinen alerjiler (serbest metin)",
    )
    kronik_hastaliklar: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="Kronik hastalıklar (serbest metin)",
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
        back_populates="hastalar",
    )
    randevular: Mapped[List["Randevu"]] = relationship(
        "Randevu",
        back_populates="hasta",
        lazy="selectin",
    )
    muayeneler: Mapped[List["Muayene"]] = relationship(
        "Muayene",
        back_populates="hasta",
        lazy="selectin",
    )

    @property
    def tam_ad(self) -> str:
        """Hastanın tam adını döndürür."""
        return f"{self.ad} {self.soyad}"

    def __repr__(self) -> str:
        return f"<Hasta(id={self.id}, ad='{self.tam_ad}', kimlik='{self.kimlik_no}')>"
