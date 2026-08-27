"""
KlinikBulut - Hasta Yönetimi API Endpoint'leri
Klinik bazlı hasta CRUD işlemleri (tenant izolasyonlu).
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.veritabani.baglanti import oturum_al
from app.modeller.hasta import Hasta
from app.modeller.kullanici import Kullanici
from app.modeller.islem_kaydi import IslemKaydi
from app.semalar.hasta import HastaOlustur, HastaGuncelle, HastaYanit, HastaListeYanit
from app.api.bagimliliklar import mevcut_kullanici_al

router = APIRouter(prefix="/api/hastalar", tags=["Hastalar"])


@router.post(
    "/",
    response_model=HastaYanit,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni hasta kaydı oluştur",
)
async def hasta_olustur(
    veri: HastaOlustur,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Mevcut klinikte yeni bir hasta kaydı oluşturur.
    Aynı kimlik numarası aynı klinikte tekrar kaydedilemez.
    """
    # Mükerrer kimlik kontrolü (aynı klinik içinde)
    from sqlalchemy import or_
    mevcut = await db.execute(
        select(Hasta).where(
            Hasta.klinik_id == kullanici.klinik_id,
            or_(
                Hasta.kimlik_no == veri.kimlik_no,
                (Hasta.telefon == veri.telefon) if veri.telefon else False
            )
        )
    )
    if mevcut.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Bu kimlik numarası ({veri.kimlik_no}) zaten kayıtlı.",
        )

    yeni_hasta = Hasta(
        klinik_id=kullanici.klinik_id,
        ad=veri.ad,
        soyad=veri.soyad,
        kimlik_no=veri.kimlik_no,
        telefon=veri.telefon,
        dogum_tarihi=veri.dogum_tarihi,
        cinsiyet=veri.cinsiyet,
        alerjiler=veri.alerjiler,
        kronik_hastaliklar=veri.kronik_hastaliklar,
    )
    db.add(yeni_hasta)
    await db.flush()
    await db.refresh(yeni_hasta)
    
    # Audit Log (İşlem Kaydı)
    log = IslemKaydi(
        klinik_id=kullanici.klinik_id,
        kullanici_id=kullanici.id,
        hasta_id=yeni_hasta.id,
        islem_tipi="HASTA_OLUSTURMA",
        detay=f"{veri.ad} {veri.soyad} kaydı açıldı."
    )
    db.add(log)
    await db.flush()

    return yeni_hasta


@router.get(
    "/",
    response_model=HastaListeYanit,
    summary="Hasta listesini getir",
)
async def hasta_listele(
    arama: Optional[str] = Query(None, description="Ad, soyad veya kimlik no ile arama"),
    sayfa: int = Query(1, ge=1, description="Sayfa numarası"),
    boyut: int = Query(20, ge=1, le=100, description="Sayfa başına kayıt sayısı"),
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Mevcut kliniğin hastalarını listeler.
    Sayfalama ve arama desteği ile.
    """
    # Temel sorgu - tenant izolasyonu
    temel_sorgu = select(Hasta).where(Hasta.klinik_id == kullanici.klinik_id)

    # Arama filtresi
    if arama:
        arama_filtresi = f"%{arama}%"
        temel_sorgu = temel_sorgu.where(
            (Hasta.ad.ilike(arama_filtresi)) |
            (Hasta.soyad.ilike(arama_filtresi)) |
            (Hasta.kimlik_no.ilike(arama_filtresi))
        )

    # Toplam sayıyı hesapla
    sayim_sorgusu = select(func.count()).select_from(temel_sorgu.subquery())
    toplam_sonuc = await db.execute(sayim_sorgusu)
    toplam = toplam_sonuc.scalar() or 0

    # Sayfalama uygula
    offset = (sayfa - 1) * boyut
    sayfalanmis_sorgu = temel_sorgu.order_by(
        Hasta.olusturma_tarihi.desc()
    ).offset(offset).limit(boyut)

    sonuc = await db.execute(sayfalanmis_sorgu)
    hastalar = sonuc.scalars().all()

    return HastaListeYanit(toplam=toplam, hastalar=hastalar)


@router.get(
    "/{hasta_id}",
    response_model=HastaYanit,
    summary="Hasta detayını getir",
)
async def hasta_detay(
    hasta_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Belirtilen hastanın detay bilgilerini döndürür (tenant izolasyonlu)."""
    sorgu = select(Hasta).where(
        Hasta.id == hasta_id,
        Hasta.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    hasta = sonuc.scalar_one_or_none()

    if hasta is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hasta bulunamadı.",
        )
        
    # Audit Log (İşlem Kaydı) - Görüntüleme
    log = IslemKaydi(
        klinik_id=kullanici.klinik_id,
        kullanici_id=kullanici.id,
        hasta_id=hasta.id,
        islem_tipi="HASTA_GORUNTULEME",
        detay="Hasta detayına erişildi."
    )
    db.add(log)
    await db.flush()

    return hasta


@router.put(
    "/{hasta_id}",
    response_model=HastaYanit,
    summary="Hasta bilgilerini güncelle",
)
async def hasta_guncelle(
    hasta_id: uuid.UUID,
    veri: HastaGuncelle,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Hasta bilgilerini günceller. Yalnızca gönderilen alanlar değişir."""
    sorgu = select(Hasta).where(
        Hasta.id == hasta_id,
        Hasta.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    hasta = sonuc.scalar_one_or_none()

    if hasta is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hasta bulunamadı.",
        )

    guncelleme_verileri = veri.model_dump(exclude_unset=True)
    for alan, deger in guncelleme_verileri.items():
        setattr(hasta, alan, deger)

    await db.flush()
    await db.refresh(hasta)

    # Audit Log (İşlem Kaydı) - Güncelleme
    log = IslemKaydi(
        klinik_id=kullanici.klinik_id,
        kullanici_id=kullanici.id,
        hasta_id=hasta.id,
        islem_tipi="HASTA_GUNCELLEME",
        detay=f"Güncellenen alanlar: {', '.join(guncelleme_verileri.keys())}"
    )
    db.add(log)
    await db.flush()

    return hasta


@router.delete(
    "/{hasta_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Hasta kaydını sil",
)
async def hasta_sil(
    hasta_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Hasta kaydını siler (tenant izolasyonlu)."""
    sorgu = select(Hasta).where(
        Hasta.id == hasta_id,
        Hasta.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    hasta = sonuc.scalar_one_or_none()

    if hasta is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hasta bulunamadı.",
        )

    await db.delete(hasta)
    
    # Audit Log (İşlem Kaydı) - Silme
    log = IslemKaydi(
        klinik_id=kullanici.klinik_id,
        kullanici_id=kullanici.id,
        hasta_id=None,
        islem_tipi="HASTA_SILME",
        detay=f"Hasta ID: {hasta_id} silindi."
    )
    db.add(log)
    await db.flush()
