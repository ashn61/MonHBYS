"""
KlinikBulut - Kullanıcı Modeli
Hekim, asistan ve yönetici rollerini destekleyen kullanıcı tablosu.
"""

import enum
import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, Enum, ForeignKey, String, DateTime, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.veritabani.temel import TemelModel


class KullaniciRolu(str, enum.Enum):
    """Sistemdeki kullanıcı rolleri."""
    super_admin = "super_admin"
    klinik_admin = "klinik_admin"
    doktor = "doktor"
    sekreter = "sekreter"


class Kullanici(TemelModel):
    """
    Kullanıcı tablosu.
    Her kullanıcı bir kliniğe bağlıdır ve hekim, asistan veya yönetici rolüne sahiptir.
    """

    __tablename__ = "kullanicilar"

    # ── Birincil Anahtar ──────────────────────────────────────────
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        comment="Benzersiz kullanıcı kimliği",
    )

    # ── Klinik İlişkisi (Tenant) ─────────────────────────────────
    klinik_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("klinikler.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
        comment="Bağlı olduğu klinik (super_admin için null olabilir)",
    )

    # ── Kullanıcı Bilgileri ───────────────────────────────────────
    ad_soyad: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Kullanıcının ad ve soyadı",
    )
    kullanici_adi: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
        index=True,
        comment="Giriş için e-posta yerine kullanılabilecek özel kullanıcı adı (örn: hastane_kodu)",
    )
    eposta: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
        index=True,
        comment="Giriş için kullanılan e-posta adresi",
    )
    sifre_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Hashlenmiş kullanıcı şifresi (bcrypt)",
    )

    # ── Rol ve Durum ──────────────────────────────────────────────
    rol: Mapped[KullaniciRolu] = mapped_column(
        Enum(KullaniciRolu, name="kullanici_rolu", create_type=True),
        nullable=False,
        comment="Kullanıcı rolü: hekim, asistan veya yönetici",
    )
    aktif_mi: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default="true",
        comment="Hesap aktif durumu",
    )

    # ── Zaman Damgası ─────────────────────────────────────────────
    olusturma_tarihi: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        comment="Kayıt oluşturma tarihi",
    )

    # ── İlişkiler (Relationships) ─────────────────────────────────
    klinik: Mapped[Optional["Klinik"]] = relationship(
        "Klinik",
        back_populates="kullanicilar",
    )
    odalar: Mapped[List["Oda"]] = relationship(
        secondary="doktor_oda_yetkileri",
        back_populates="yetkili_doktorlar",
        lazy="selectin",
    )
    hekim_randevulari: Mapped[List["Randevu"]] = relationship(
        "Randevu",
        back_populates="hekim",
        foreign_keys="[Randevu.hekim_id]",
        lazy="selectin",
    )
    hekim_muayeneleri: Mapped[List["Muayene"]] = relationship(
        "Muayene",
        back_populates="hekim",
        foreign_keys="[Muayene.hekim_id]",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return f"<Kullanici(id={self.id}, ad='{self.ad_soyad}', rol='{self.rol.value}')>"
