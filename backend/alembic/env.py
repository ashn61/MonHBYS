"""
KlinikBulut - Alembic Migration Ortamı
Async engine desteği ile veritabanı migration yönetimi.
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.ext.asyncio import async_engine_from_config

from app.yapilandirma import ayarlar
from app.veritabani.temel import TemelModel

# Tüm modelleri import et - metadata'ya kayıt olmaları için zorunlu
import app.modeller  # noqa: F401

# ── Alembic Yapılandırması ────────────────────────────────────────
config = context.config

# Logging yapılandırması
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# SQLAlchemy metadata - autogenerate bu nesneyi kullanır
target_metadata = TemelModel.metadata

# Veritabanı URL'sini ortam değişkeninden ayarla
config.set_main_option("sqlalchemy.url", ayarlar.VERITABANI_URL)


def cevrimdisi_migration_calistir() -> None:
    """
    Çevrimdışı (offline) migration modu.
    Veritabanı bağlantısı olmadan SQL betiklerini üretir.
    Kullanım: alembic upgrade head --sql
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def migration_calistir(baglanti):
    """
    Çevrimiçi (online) migration modu.
    Aktif veritabanı bağlantısı üzerinden migration uygular.
    """
    context.configure(
        connection=baglanti,
        target_metadata=target_metadata,
        compare_type=True,           # Kolon tipi değişikliklerini algıla
        compare_server_default=True,  # Server default değişikliklerini algıla
    )

    with context.begin_transaction():
        context.run_migrations()


async def async_migration_calistir() -> None:
    """
    Async engine ile çevrimiçi migration çalıştırır.
    asyncpg sürücüsü ile uyumlu çalışır.
    """
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as baglanti:
        await baglanti.run_sync(migration_calistir)

    await connectable.dispose()


# ── Migration Modunu Belirle ve Çalıştır ──────────────────────────
if context.is_offline_mode():
    cevrimdisi_migration_calistir()
else:
    asyncio.run(async_migration_calistir())
