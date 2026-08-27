"""
KlinikBulut - Kullanıcı Yönetimi API Endpoint'leri
Sadece yöneticilerin kendi kliniklerine ait kullanıcıları listelemesi içindir.
"""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.veritabani.baglanti import oturum_al
from app.modeller.kullanici import Kullanici, KullaniciRolu
from app.semalar.kullanici import KullaniciYanit, KullaniciOlustur
from app.guvenlik.sifre_yonetici import sifre_hashle
from app.api.bagimliliklar import mevcut_kullanici_al

router = APIRouter(prefix="/api/kullanicilar", tags=["Kullanıcı Yönetimi"])


@router.get(
    "/",
    response_model=List[KullaniciYanit],
    summary="Klinik kullanıcılarını listele",
)
async def kullanicilari_getir(
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Giriş yapmış kullanıcının kliniğine ait olan tüm personelleri listeler.
    Yalnızca yönetici rolündeki kullanıcılar bu listeyi görebilir.
    """
    if kullanici.rol != KullaniciRolu.yonetici:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu işlem için yönetici yetkisi gereklidir.",
        )

    sorgu = select(Kullanici).where(Kullanici.klinik_id == kullanici.klinik_id)
    sonuc = await db.execute(sorgu)
    kullanicilar = sonuc.scalars().all()

    return kullanicilar


@router.get(
    "/hekimler",
    response_model=List[KullaniciYanit],
    summary="Kliniğe ait hekimleri listele",
)
async def hekimleri_getir(
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Giriş yapmış personelin kendi kliniğindeki doktorları (hekimleri) listeler.
    Sekreter veya hekim randevu oluştururken bu endpoint'i kullanabilir.
    """
    sorgu = select(Kullanici).where(
        Kullanici.klinik_id == kullanici.klinik_id,
        Kullanici.rol == KullaniciRolu.doktor,
        Kullanici.aktif_mi == True
    )
    sonuc = await db.execute(sorgu)
    return sonuc.scalars().all()

@router.post(
    "/",
    response_model=KullaniciYanit,
    status_code=status.HTTP_201_CREATED,
    summary="Kliniğe yeni personel ekle",
)
async def kullanici_ekle(
    veri: KullaniciOlustur,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Yönetici tarafından kliniğe yeni personel (hekim, asistan vb.) ekler.
    """
    if kullanici.rol != KullaniciRolu.yonetici:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu işlem için yönetici yetkisi gereklidir.",
        )

    # E-posta benzersizlik kontrolü
    mevcut = await db.execute(
        select(Kullanici).where(Kullanici.eposta == veri.eposta)
    )
    if mevcut.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu e-posta adresi zaten kayıtlı.",
        )

    # Yeni kullanıcı oluştur (Aynı kliniğe atanır)
    yeni_kullanici = Kullanici(
        klinik_id=kullanici.klinik_id,
        ad_soyad=veri.ad_soyad,
        eposta=veri.eposta,
        sifre_hash=sifre_hashle(veri.sifre),
        rol=KullaniciRolu(veri.rol),
    )
    db.add(yeni_kullanici)
    await db.flush()
    await db.refresh(yeni_kullanici)

    return yeni_kullanici

