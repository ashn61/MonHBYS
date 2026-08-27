"""
KlinikBulut - Oda (Poliklinik) Modeli
Kliniklere ait fiziksel veya sanal odalar ve hekimlerin bu odalara yetkileri.
"""

import uuid
from datetime import datetime
from typing import List

from sqlalchemy import String, Boolean, Text, ForeignKey, DateTime, func, Table, Column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel


# ── Many-to-Many Ara Tablo (Doktor - Oda Yetkileri) ──────────────
doktor_oda_yetkileri = Table(
    "doktor_oda_yetkileri",
    TemelModel.metadata,
    Column("kullanici_id", UUID(as_uuid=True), ForeignKey("kullanicilar.id", ondelete="CASCADE"), primary_key=True),
    Column("oda_id", UUID(as_uuid=True), ForeignKey("odalar.id", ondelete="CASCADE"), primary_key=True),
)


class Oda(TemelModel):
    """
    Oda / Poliklinik tablosu.
    Her oda bir kliniğe bağlıdır.
    """

    __tablename__ = "odalar"

    # ── Birincil Anahtar ──────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz oda kimliği",
    )

    # ── Klinik İlişkisi ──────────────────────────────────────────
    klinik_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("klinikler.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # ── Oda Bilgileri ─────────────────────────────────────────────
    oda_kodu_adi: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Oda adı veya kodu (örn: Oda 101 - Lazer)",
    )
    aciklama: Mapped[str] = mapped_column(
        Text,
        nullable=True,
        comment="Oda hakkında ek bilgi",
    )
    aktif_mi: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        comment="Oda kullanımda mı?",
    )

    # ── Zaman Damgası ─────────────────────────────────────────────
    olusturma_tarihi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="Kayıt oluşturma tarihi",
    )

    # ── İlişkiler ─────────────────────────────────────────────────
    klinik: Mapped["Klinik"] = relationship(
        "Klinik",
        back_populates="odalar",
    )
    yetkili_doktorlar: Mapped[List["Kullanici"]] = relationship(
        secondary="doktor_oda_yetkileri",
        back_populates="odalar",
        lazy="selectin",
    )
    muayeneler: Mapped[List["Muayene"]] = relationship(
        "Muayene",
        back_populates="oda",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Oda(id={self.id}, ad='{self.oda_kodu_adi}')>"
