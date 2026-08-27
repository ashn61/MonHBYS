"""
KlinikBulut - Randevu API Endpoint'leri
Hasta-hekim randevu oluşturma, listeleme ve durum güncelleme.
"""

import uuid
from datetime import date, datetime, timedelta
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.veritabani.baglanti import oturum_al
from app.modeller.randevu import Randevu, RandevuDurumu
from app.modeller.hasta import Hasta
from app.modeller.kullanici import Kullanici
from app.semalar.randevu import RandevuOlustur, RandevuGuncelle, RandevuYanit
from app.api.bagimliliklar import mevcut_kullanici_al

router = APIRouter(prefix="/api/randevular", tags=["Randevular"])


@router.post(
    "/",
    response_model=RandevuYanit,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni randevu oluştur",
)
async def randevu_olustur(
    veri: RandevuOlustur,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Mevcut klinikte yeni bir randevu oluşturur.
    Hasta ve hekimin aynı kliniğe ait olduğu doğrulanır.
    """
    # Hasta varlık ve klinik kontrolü
    hasta_sorgu = await db.execute(
        select(Hasta).where(
            Hasta.id == veri.hasta_id,
            Hasta.klinik_id == kullanici.klinik_id,
        )
    )
    if hasta_sorgu.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hasta bulunamadı veya bu kliniğe ait değil.",
        )

    # Hekim varlık ve klinik kontrolü
    hekim_sorgu = await db.execute(
        select(Kullanici).where(
            Kullanici.id == veri.hekim_id,
            Kullanici.klinik_id == kullanici.klinik_id,
        )
    )
    if hekim_sorgu.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hekim bulunamadı veya bu kliniğe ait değil.",
        )

    yeni_randevu = Randevu(
        klinik_id=kullanici.klinik_id,
        hasta_id=veri.hasta_id,
        hekim_id=veri.hekim_id,
        randevu_tarihi=veri.randevu_tarihi,
        durum=RandevuDurumu.bekliyor,
        notlar=veri.notlar,
    )
    db.add(yeni_randevu)
    await db.flush()
    await db.refresh(yeni_randevu)
    return yeni_randevu


@router.get(
    "/",
    response_model=List[RandevuYanit],
    summary="Randevu listesini getir",
)
async def randevu_listele(
    tarih: Optional[date] = Query(None, description="Belirli bir güne göre filtrele (YYYY-MM-DD)"),
    hekim_id: Optional[uuid.UUID] = Query(None, description="Hekim bazlı filtre"),
    durum: Optional[str] = Query(None, description="Durum filtresi"),
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Mevcut kliniğin randevularını listeler.
    Tarih, hekim ve durum filtresi uygulanabilir.
    """
    sorgu = select(Randevu).where(Randevu.klinik_id == kullanici.klinik_id)

    # Tarih filtresi (gün bazlı)
    if tarih:
        gun_basi = datetime.combine(tarih, datetime.min.time())
        gun_sonu = gun_basi + timedelta(days=1)
        sorgu = sorgu.where(
            and_(
                Randevu.randevu_tarihi >= gun_basi,
                Randevu.randevu_tarihi < gun_sonu,
            )
        )

    # Hekim filtresi
    if hekim_id:
        sorgu = sorgu.where(Randevu.hekim_id == hekim_id)

    # Durum filtresi
    if durum:
        sorgu = sorgu.where(Randevu.durum == RandevuDurumu(durum))

    sorgu = sorgu.order_by(Randevu.randevu_tarihi.asc())

    sonuc = await db.execute(sorgu)
    randevular = sonuc.scalars().all()
    return randevular


@router.get(
    "/{randevu_id}",
    response_model=RandevuYanit,
    summary="Randevu detayını getir",
)
async def randevu_detay(
    randevu_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Belirtilen randevunun detayını döndürür."""
    sorgu = select(Randevu).where(
        Randevu.id == randevu_id,
        Randevu.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    randevu = sonuc.scalar_one_or_none()

    if randevu is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Randevu bulunamadı.",
        )
    return randevu


@router.patch(
    "/{randevu_id}",
    response_model=RandevuYanit,
    summary="Randevu güncelle / durum değiştir",
)
async def randevu_guncelle(
    randevu_id: uuid.UUID,
    veri: RandevuGuncelle,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Randevu bilgilerini veya durumunu günceller.
    Durum geçişi: bekliyor → geldi → tamamlandi veya bekliyor → iptal
    """
    sorgu = select(Randevu).where(
        Randevu.id == randevu_id,
        Randevu.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    randevu = sonuc.scalar_one_or_none()

    if randevu is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Randevu bulunamadı.",
        )

    guncelleme_verileri = veri.model_dump(exclude_unset=True)

    # Durum güncellemesi varsa enum'a çevir
    if "durum" in guncelleme_verileri:
        guncelleme_verileri["durum"] = RandevuDurumu(guncelleme_verileri["durum"])

    for alan, deger in guncelleme_verileri.items():
        setattr(randevu, alan, deger)

    await db.flush()
    await db.refresh(randevu)
    return randevu
