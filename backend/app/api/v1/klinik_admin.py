from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import uuid

from app.veritabani.baglanti import oturum_al
from app.modeller.kullanici import Kullanici, KullaniciRolu
from app.modeller.oda import Oda, doktor_oda_yetkileri
from app.api.bagimliliklar import abonelik_kontrolu, rol_gerekli
from app.semalar.kullanici import KullaniciYanit, KullaniciOlustur
from app.semalar.oda import OdaYanit, OdaOlustur, OdaDoktorAta
from app.modeller.islem_kaydi import IslemKaydi
from app.guvenlik.sifre_yonetici import sifre_hashle

router = APIRouter(
    prefix="/api/v1/klinik-admin",
    tags=["Klinik Admin"],
    dependencies=[Depends(rol_gerekli(["klinik_admin"])), Depends(abonelik_kontrolu)]
)

@router.get("/personel", response_model=List[KullaniciYanit])
async def personelleri_getir(
    db: AsyncSession = Depends(oturum_al),
    admin: Kullanici = Depends(abonelik_kontrolu)
):
    """Kendi kliniğindeki tüm kullanıcıları listeler."""
    sorgu = select(Kullanici).where(Kullanici.klinik_id == admin.klinik_id).order_by(Kullanici.olusturma_tarihi.desc())
    sonuc = await db.execute(sorgu)
    return sonuc.scalars().all()

@router.post("/personel", response_model=KullaniciYanit, status_code=status.HTTP_201_CREATED)
async def personel_ekle(
    veri: KullaniciOlustur, 
    db: AsyncSession = Depends(oturum_al),
    admin: Kullanici = Depends(abonelik_kontrolu)
):
    """Kendi kliniğine doktor veya sekreter ekler."""
    if veri.rol not in ["doktor", "sekreter", "klinik_admin"]:
        raise HTTPException(status_code=400, detail="Geçersiz rol.")
        
    yeni_personel = Kullanici(
        klinik_id=admin.klinik_id,
        ad_soyad=veri.ad_soyad,
        eposta=veri.eposta,
        sifre_hash=sifre_hashle(veri.sifre),
        rol=KullaniciRolu(veri.rol)
    )
    db.add(yeni_personel)
    await db.commit()
    await db.refresh(yeni_personel)
    return yeni_personel

@router.get("/odalar", response_model=List[OdaYanit])
async def odalari_getir(
    db: AsyncSession = Depends(oturum_al),
    admin: Kullanici = Depends(abonelik_kontrolu)
):
    """Kendi kliniğindeki odaları (poliklinikleri) listeler."""
    sorgu = select(Oda).where(Oda.klinik_id == admin.klinik_id).order_by(Oda.olusturma_tarihi.desc())
    sonuc = await db.execute(sorgu)
    return sonuc.scalars().all()

@router.post("/odalar", response_model=OdaYanit, status_code=status.HTTP_201_CREATED)
async def oda_olustur(
    veri: OdaOlustur, 
    db: AsyncSession = Depends(oturum_al),
    admin: Kullanici = Depends(abonelik_kontrolu)
):
    """Kliniğe yeni bir poliklinik / oda ekler."""
    yeni_oda = Oda(
        klinik_id=admin.klinik_id,
        oda_kodu_adi=veri.oda_kodu_adi,
        aciklama=veri.aciklama,
        aktif_mi=veri.aktif_mi
    )
    db.add(yeni_oda)
    await db.commit()
    await db.refresh(yeni_oda)
    return yeni_oda

@router.post("/odalar/{oda_id}/doktor-ata", status_code=status.HTTP_200_OK)
async def odaya_doktor_ata(
    oda_id: uuid.UUID,
    veri: OdaDoktorAta,
    db: AsyncSession = Depends(oturum_al),
    admin: Kullanici = Depends(abonelik_kontrolu)
):
    """Belirli bir odaya doktor yetkilendirmesi yapar."""
    # Odayı bul
    sorgu_oda = select(Oda).where(Oda.id == oda_id, Oda.klinik_id == admin.klinik_id)
    oda = (await db.execute(sorgu_oda)).scalar_one_or_none()
    
    if not oda:
        raise HTTPException(status_code=404, detail="Oda bulunamadı veya yetkiniz yok.")
        
    # Doktorları bul
    sorgu_doktorlar = select(Kullanici).where(
        Kullanici.id.in_(veri.doktor_idleri),
        Kullanici.klinik_id == admin.klinik_id,
        Kullanici.rol == KullaniciRolu.doktor
    )
    doktorlar = (await db.execute(sorgu_doktorlar)).scalars().all()
    
    # Mevcut doktorları temizle ve yenilerini ata
    oda.yetkili_doktorlar.clear()
    oda.yetkili_doktorlar.extend(doktorlar)
    
    await db.commit()
    return {"mesaj": f"{len(doktorlar)} doktor odaya başarıyla atandı."}


@router.get("/islem-kayitlari")
async def islem_kayitlarini_getir(
    db: AsyncSession = Depends(oturum_al),
    admin: Kullanici = Depends(abonelik_kontrolu)
):
    """Kliniğe ait tüm KVKK işlem kayıtlarını (audit log) döndürür."""
    sorgu = select(IslemKaydi).where(IslemKaydi.klinik_id == admin.klinik_id).order_by(IslemKaydi.zaman.desc())
    sonuc = await db.execute(sorgu)
    kayitlar = sonuc.scalars().all()
    return kayitlar
