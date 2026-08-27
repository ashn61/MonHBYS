"""
KlinikBulut - Anamnez Şablonu Modeli
Dinamik, JSON-driven form yapılandırmasını saklayan tablo.
Branşa göre farklı anamnez formları JSON olarak tanımlanır.
"""

import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy import Boolean, ForeignKey, Index, Integer, String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel


class AnamnezSablonu(TemelModel):
    """
    Anamnez (hasta öyküsü) şablon tablosu.

    sablon_semasi JSON alanı aşağıdaki yapıda dinamik form alanlarını tanımlar:

    Örnek sablon_semasi:
    {
        "alanlar": [
            {
                "alan_adi": "bas_agrisi_suresi",
                "etiket": "Baş ağrısı ne kadar süredir devam ediyor?",
                "tip": "select",
                "secenekler": ["1 haftadan az", "1-4 hafta", "1 aydan fazla"],
                "zorunlu": true
            },
            {
                "alan_adi": "agrinin_siddeti",
                "etiket": "Ağrı şiddetini 1-10 arası puanlayınız",
                "tip": "number",
                "min": 1,
                "max": 10,
                "zorunlu": true
            },
            {
                "alan_adi": "ek_notlar",
                "etiket": "Ek notlarınız",
                "tip": "textarea",
                "zorunlu": false
            }
        ]
    }

    Desteklenen alan tipleri: text, textarea, number, select, multiselect,
    checkbox, radio, date, slider
    """

    __tablename__ = "anamnez_sablonlari"

    # ── Tablo Kısıtlamaları ve İndeksler ──────────────────────────
    __table_args__ = (
        Index(
            "ix_anamnez_sablon_semasi_gin",
            "sablon_semasi",
            postgresql_using="gin",
        ),
        {"comment": "Dinamik anamnez form şablonları"},
    )

    # ── Birincil Anahtar ──────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz şablon kimliği",
    )

    # ── Klinik İlişkisi (Opsiyonel - NULL ise genel şablon) ──────
    klinik_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("klinikler.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
        comment="NULL ise genel şablon, değilse kliniğe özel",
    )

    # ── Hekim İlişkisi (Opsiyonel) ────────────────────────────────
    hekim_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("kullanicilar.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
        comment="NULL ise tüm kliniğin ortak şablonu, değilse hekime özel",
    )

    # ── Şablon Bilgileri ──────────────────────────────────────────
    brans: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
        comment="Hedef branş (ör: Nöroloji, Psikoloji)",
    )
    sablon_adi: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Şablon başlığı (ör: Nöroloji Genel Anamnez)",
    )
    sablon_semasi: Mapped[dict] = mapped_column(
        JSON,
        nullable=False,
        comment="Dinamik form alan tanımları (JSON Schema)",
    )

    # ── Versiyon ve Durum ─────────────────────────────────────────
    versiyon: Mapped[int] = mapped_column(
        Integer,
        default=1,
        server_default="1",
        comment="Şablon versiyonu (her güncelleme artırılır)",
    )
    aktif_mi: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        comment="Şablon aktif mi? Pasif şablonlar kullanılamaz",
    )

    # ── Zaman Damgası ─────────────────────────────────────────────
    olusturma_tarihi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="Şablon oluşturma tarihi",
    )

    # ── İlişkiler (Relationships) ─────────────────────────────────
    klinik: Mapped[Optional["Klinik"]] = relationship(
        "Klinik",
        back_populates="anamnez_sablonlari",
    )
    hekim: Mapped[Optional["Kullanici"]] = relationship(
        "Kullanici",
        foreign_keys=[hekim_id],
    )
    muayeneler: Mapped[List["Muayene"]] = relationship(
        "Muayene",
        back_populates="sablon",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        kapsam = "Genel" if self.klinik_id is None else f"Klinik({self.klinik_id})"
        return f"<AnamnezSablonu(id={self.id}, ad='{self.sablon_adi}', brans='{self.brans}', kapsam={kapsam})>"
