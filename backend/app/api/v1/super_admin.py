from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.veritabani.baglanti import oturum_al
from app.api.bagimliliklar import mevcut_kullanici_al, rol_gerekli
from app.semalar.klinik import KlinikYanit, KlinikOlustur, KlinikGuncelle
from app.modeller.kullanici import Kullanici, KullaniciRolu
from app.modeller.klinik import Klinik, KlinikDurumu
from app.guvenlik.sifre_yonetici import sifre_hashle

router = APIRouter(
    prefix="/api/v1/super-admin",
    tags=["Super Admin"],
    dependencies=[Depends(rol_gerekli(["super_admin"]))]
)

@router.get("/klinikler", response_model=List[KlinikYanit])
async def tum_klinikleri_listele(db: AsyncSession = Depends(oturum_al)):
    """Sistemdeki tüm klinikleri listeler (Sadece Super Admin)."""
    sorgu = select(Klinik).order_by(Klinik.olusturma_tarihi.desc())
    sonuc = await db.execute(sorgu)
    return sonuc.scalars().all()

@router.post("/klinikler", response_model=KlinikYanit, status_code=status.HTTP_201_CREATED)
async def klinik_olustur(klinik_veri: KlinikOlustur, db: AsyncSession = Depends(oturum_al)):
    """Sisteme yeni bir klinik ve bu kliniğin ana yöneticisini (master) tanımlar."""
    # Hastane kodu kontrolü
    mevcut_klinik = await db.execute(select(Klinik).where(Klinik.hastane_kodu == klinik_veri.hastane_kodu))
    if mevcut_klinik.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Bu hastane kodu zaten kullanılıyor.")

    yeni_klinik = Klinik(
        hastane_kodu=klinik_veri.hastane_kodu,
        klinik_adi=klinik_veri.klinik_adi,
        brans=klinik_veri.brans,
        telefon=klinik_veri.telefon,
        eposta=klinik_veri.eposta,
        durum=KlinikDurumu.aktif
    )
    db.add(yeni_klinik)
    await db.flush()  # Klinik ID'sini almak için
    
    # Master kullanıcı oluştur (Hastane Kodu ile giriş yapacak kişi)
    master_kullanici = Kullanici(
        klinik_id=yeni_klinik.id,
        ad_soyad=f"{klinik_veri.klinik_adi} Yöneticisi",
        kullanici_adi=klinik_veri.hastane_kodu,
        eposta=klinik_veri.eposta, # Eposta zorunlu olmadığından None olabilir, tabloda null bırakıldı veya eposta girildiyse onu kullanır
        sifre_hash=sifre_hashle(klinik_veri.ana_sifre),
        rol=KullaniciRolu.klinik_admin,
        aktif_mi=True
    )
    db.add(master_kullanici)
    
    await db.commit()
    await db.refresh(yeni_klinik)
    return yeni_klinik

@router.patch("/klinikler/{klinik_id}/durum", response_model=KlinikYanit)
async def klinik_durum_guncelle(
    klinik_id: str, 
    guncelleme: KlinikGuncelle, 
    db: AsyncSession = Depends(oturum_al)
):
    """Kliniğin aktif, pasif veya askıda durumunu ve abonelik süresini günceller."""
    sorgu = select(Klinik).where(Klinik.id == klinik_id)
    sonuc = await db.execute(sorgu)
    klinik = sonuc.scalar_one_or_none()
    
    if not klinik:
        raise HTTPException(status_code=404, detail="Klinik bulunamadı")
        
    if guncelleme.durum:
        klinik.durum = KlinikDurumu(guncelleme.durum)
    if guncelleme.abonelik_bitis_tarihi is not None:
        klinik.abonelik_bitis_tarihi = guncelleme.abonelik_bitis_tarihi
        
    await db.commit()
    await db.refresh(klinik)
    return klinik
