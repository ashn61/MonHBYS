"""
KlinikBulut - Modeller Paketi
Tüm SQLAlchemy modellerini toplu olarak dışa aktarır.
Bu dosya Alembic'in tüm modelleri otomatik keşfetmesini sağlar.
"""

# Tüm modelleri import et - Alembic autogenerate için gerekli
from app.modeller.klinik import Klinik
from app.modeller.oda import Oda
from app.modeller.kullanici import Kullanici, KullaniciRolu
from app.modeller.hasta import Hasta
from app.modeller.anamnez_sablonu import AnamnezSablonu
from app.modeller.randevu import Randevu, RandevuDurumu
from app.modeller.muayene import Muayene
from app.modeller.islem_kaydi import IslemKaydi

__all__ = [
    "Klinik",
    "Oda",
    "Kullanici",
    "KullaniciRolu",
    "Hasta",
    "AnamnezSablonu",
    "Randevu",
    "RandevuDurumu",
    "Muayene",
    "IslemKaydi",
]
