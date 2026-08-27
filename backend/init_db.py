import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.yapilandirma import ayarlar
from app.veritabani.temel import TemelModel
import app.modeller  # Modellerin Base'e kaydedilmesi için

async def init_models():
    engine = create_async_engine(ayarlar.VERITABANI_URL, echo=True)
    async with engine.begin() as conn:
        # Tüm tabloları oluştur
        await conn.run_sync(TemelModel.metadata.drop_all)
        await conn.run_sync(TemelModel.metadata.create_all)
    print("Tablolar başarıyla oluşturuldu!")

if __name__ == "__main__":
    asyncio.run(init_models())
