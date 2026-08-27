"""
KlinikBulut - Anamnez Şablonu API Endpoint'leri
Branş bazlı dinamik form şablonlarının CRUD yönetimi.
"""

import uuid
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.veritabani.baglanti import oturum_al
from app.modeller.anamnez_sablonu import AnamnezSablonu
from app.modeller.kullanici import Kullanici
from app.semalar.anamnez_sablonu import (
    AnamnezSablonuOlustur,
    AnamnezSablonuGuncelle,
    AnamnezSablonuYanit,
)
from app.api.bagimliliklar import mevcut_kullanici_al

router = APIRouter(prefix="/api/anamnez-sablonlari", tags=["Anamnez Şablonları"])


@router.post(
    "/",
    response_model=AnamnezSablonuYanit,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni anamnez şablonu oluştur",
)
async def sablon_olustur(
    veri: AnamnezSablonuOlustur,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Yeni bir anamnez form şablonu oluşturur.
    klinik_id gönderilmezse kliniğe özel şablon olarak kaydedilir.
    """
    yeni_sablon = AnamnezSablonu(
        klinik_id=veri.klinik_id or kullanici.klinik_id,
        brans=veri.brans,
        sablon_adi=veri.sablon_adi,
        sablon_semasi=veri.sablon_semasi.model_dump(),
    )
    db.add(yeni_sablon)
    await db.flush()
    await db.refresh(yeni_sablon)
    return yeni_sablon


@router.get(
    "/",
    response_model=List[AnamnezSablonuYanit],
    summary="Şablon listesini getir",
)
async def sablon_listele(
    brans: Optional[str] = Query(None, description="Branşa göre filtrele"),
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Mevcut kliniğin şablonlarını ve genel şablonları listeler.
    Opsiyonel branş filtresi uygulanabilir.
    """
    # Kliniğe özel + genel (klinik_id=NULL) şablonları getir
    sorgu = select(AnamnezSablonu).where(
        or_(
            AnamnezSablonu.klinik_id == kullanici.klinik_id,
            AnamnezSablonu.klinik_id.is_(None),
        ),
        AnamnezSablonu.aktif_mi == True,  # noqa: E712
    )

    if brans:
        sorgu = sorgu.where(AnamnezSablonu.brans.ilike(f"%{brans}%"))

    sorgu = sorgu.order_by(AnamnezSablonu.brans, AnamnezSablonu.sablon_adi)

    sonuc = await db.execute(sorgu)
    sablonlar = sonuc.scalars().all()
    return sablonlar


@router.get(
    "/{sablon_id}",
    response_model=AnamnezSablonuYanit,
    summary="Şablon detayını getir",
)
async def sablon_detay(
    sablon_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Belirtilen anamnez şablonunun detayını döndürür."""
    sorgu = select(AnamnezSablonu).where(
        AnamnezSablonu.id == sablon_id,
        or_(
            AnamnezSablonu.klinik_id == kullanici.klinik_id,
            AnamnezSablonu.klinik_id.is_(None),
        ),
    )
    sonuc = await db.execute(sorgu)
    sablon = sonuc.scalar_one_or_none()

    if sablon is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Anamnez şablonu bulunamadı.",
        )
    return sablon


@router.put(
    "/{sablon_id}",
    response_model=AnamnezSablonuYanit,
    summary="Şablonu güncelle",
)
async def sablon_guncelle(
    sablon_id: uuid.UUID,
    veri: AnamnezSablonuGuncelle,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Anamnez şablonunu günceller.
    Şema güncellendiğinde versiyon otomatik artırılır.
    """
    sorgu = select(AnamnezSablonu).where(
        AnamnezSablonu.id == sablon_id,
        AnamnezSablonu.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    sablon = sonuc.scalar_one_or_none()

    if sablon is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Anamnez şablonu bulunamadı veya bu kliniğe ait değil.",
        )

    guncelleme_verileri = veri.model_dump(exclude_unset=True)

    # Şema güncelleniyorsa versiyonu artır
    if "sablon_semasi" in guncelleme_verileri and guncelleme_verileri["sablon_semasi"] is not None:
        guncelleme_verileri["sablon_semasi"] = veri.sablon_semasi.model_dump()
        sablon.versiyon += 1

    for alan, deger in guncelleme_verileri.items():
        setattr(sablon, alan, deger)

    await db.flush()
    await db.refresh(sablon)
    return sablon
