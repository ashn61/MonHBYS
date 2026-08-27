"""
KlinikBulut - Veritabanı Temel Sınıfı (DeclarativeBase)
Tüm SQLAlchemy modelleri bu temel sınıftan türer.
"""

from sqlalchemy.orm import DeclarativeBase, MappedAsDataclass


class TemelModel(DeclarativeBase):
    """
    Tüm veritabanı modellerinin miras aldığı temel sınıf.
    Alembic migration'ları bu sınıfın metadata'sını kullanır.
    """
    pass
