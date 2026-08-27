"""
KlinikBulut - İşlem Kaydı (Audit Log) Modeli
Sistemdeki kritik kullanıcı işlemlerini (hasta görüntüleme, muayene silme vb.) kayıt altına alır.
"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, String, Text, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel

class IslemKaydi(TemelModel):
    """
    Kullanıcıların yaptığı operasyonların güvenlik ve KVKK uyumluluğu için loglandığı tablo.
    """

    __tablename__ = "islem_kayitlari"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz log kimliği",
    )

    klinik_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("klinikler.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="İşlemin yapıldığı klinik",
    )

    kullanici_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("kullanicilar.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="İşlemi gerçekleştiren kullanıcı",
    )

    hasta_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("hastalar.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
        comment="İşlem yapılan hasta (opsiyonel)",
    )

    islem_tipi: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
        comment="İşlem kategorisi (örn: GORUNTULEME, GUNCELLEME, SILME)",
    )

    detay: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="İşlemle ilgili ekstra açıklamalar veya önceki veriler",
    )

    zaman: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
        comment="İşlemin gerçekleştiği zaman",
    )

    def __repr__(self) -> str:
        return f"<IslemKaydi(id={self.id}, tip='{self.islem_tipi}')>"
