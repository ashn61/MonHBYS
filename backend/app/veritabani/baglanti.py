"""
KlinikBulut - Veritabanı Bağlantı Yönetimi
Async SQLAlchemy engine ve session factory.
"""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.yapilandirma import ayarlar

# ── Async Engine ──────────────────────────────────────────────────────
# PostgreSQL bağlantı havuzu (connection pool) ayarları
motor = create_async_engine(
    ayarlar.VERITABANI_URL,
    echo=ayarlar.DEBUG,           # SQL loglarını göster (geliştirme modunda)
                      # Havuzdaki sabit bağlantı sayısı
                   # Yoğunlukta ek bağlantı limiti
    pool_pre_ping=True,            # Bağlantı sağlık kontrolü
    pool_recycle=3600,             # 1 saat sonra bağlantıları yenile
)

# ── Oturum Fabrikası (Session Factory) ────────────────────────────────
OturumFabrikasi = async_sessionmaker(
    bind=motor,
    class_=AsyncSession,
    expire_on_commit=False,        # Commit sonrası nesneler geçerli kalsın
    autoflush=False,
)


async def oturum_al() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency injection için async veritabanı oturumu sağlar.
    
    Kullanım:
        @router.get("/")
        async def endpoint(db: AsyncSession = Depends(oturum_al)):
            ...
    """
    async with OturumFabrikasi() as oturum:
        try:
            yield oturum
            await oturum.commit()
        except Exception:
            await oturum.rollback()
            raise
        finally:
            await oturum.close()
