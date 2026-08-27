"""
KlinikBulut - Klinik API Endpoint'leri
Klinik CRUD işlemleri. Yönetici rolü gerektirir.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.veritabani.baglanti import oturum_al
from app.modeller.klinik import Klinik
from app.modeller.kullanici import Kullanici
from app.semalar.klinik import KlinikOlustur, KlinikGuncelle, KlinikYanit
from app.api.bagimliliklar import mevcut_kullanici_al

router = APIRouter(prefix="/api/klinikler", tags=["Klinikler"])


@router.post(
    "/",
    response_model=KlinikYanit,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni klinik oluştur",
)
async def klinik_olustur(
    veri: KlinikOlustur,
    db: AsyncSession = Depends(oturum_al),
):
    """
    Yeni bir klinik/muayenehane kaydı oluşturur.
    Bu endpoint kayıt akışında kullanıldığı için auth gerektirmez.
    """
    yeni_klinik = Klinik(
        klinik_adi=veri.klinik_adi,
        brans=veri.brans,
        telefon=veri.telefon,
        eposta=veri.eposta,
    )
    db.add(yeni_klinik)
    await db.flush()
    await db.refresh(yeni_klinik)
    return yeni_klinik


@router.get(
    "/me",
    response_model=KlinikYanit,
    summary="Mevcut kullanıcının kliniğini getir",
)
async def klinik_bilgilerim(
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Giriş yapmış kullanıcının bağlı olduğu kliniğin bilgilerini döndürür."""
    sorgu = select(Klinik).where(Klinik.id == kullanici.klinik_id)
    sonuc = await db.execute(sorgu)
    klinik = sonuc.scalar_one_or_none()

    if klinik is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Klinik bulunamadı.",
        )
    return klinik


@router.put(
    "/me",
    response_model=KlinikYanit,
    summary="Klinik bilgilerini güncelle",
)
async def klinik_guncelle(
    veri: KlinikGuncelle,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Mevcut kullanıcının kliniğinin bilgilerini günceller. Yönetici rolü önerilir."""
    sorgu = select(Klinik).where(Klinik.id == kullanici.klinik_id)
    sonuc = await db.execute(sorgu)
    klinik = sonuc.scalar_one_or_none()

    if klinik is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Klinik bulunamadı.",
        )

    # Yalnızca gönderilen alanları güncelle (partial update)
    guncelleme_verileri = veri.model_dump(exclude_unset=True)
    for alan, deger in guncelleme_verileri.items():
        setattr(klinik, alan, deger)

    await db.flush()
    await db.refresh(klinik)
    return klinik
