from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List
import uuid

from app.veritabani.baglanti import oturum_al
from app.modeller.kullanici import Kullanici
from app.modeller.muayene import Muayene
from app.api.bagimliliklar import abonelik_kontrolu, rol_gerekli, oda_yetkisi_dogrula
from app.semalar.oda import OdaYanit
from app.semalar.muayene import MuayeneYanit, MuayeneOlustur

router = APIRouter(
    prefix="/api/v1/doktor",
    tags=["Doktor"],
    dependencies=[Depends(rol_gerekli(["doktor", "klinik_admin"])), Depends(abonelik_kontrolu)]
)

@router.get("/odalar", response_model=List[OdaYanit])
async def yetkili_odalari_getir(doktor: Kullanici = Depends(abonelik_kontrolu)):
    """Doktorun yetkili olduğu odaları listeler."""
    return doktor.odalar

@router.post("/odalar/{oda_id}/muayene", response_model=MuayeneYanit, status_code=status.HTTP_201_CREATED)
async def odaya_muayene_kaydet(
    muayene_veri: MuayeneOlustur,
    oda_id: uuid.UUID = Depends(oda_yetkisi_dogrula()),
    db: AsyncSession = Depends(oturum_al),
    doktor: Kullanici = Depends(abonelik_kontrolu)
):
    """
    Yetkili olunan bir odada muayene başlatır ve form verisini (JSON) kaydeder.
    """
    yeni_muayene = Muayene(
        klinik_id=doktor.klinik_id,
        hasta_id=uuid.UUID(muayene_veri.hasta_id),
        hekim_id=doktor.id,
        randevu_id=uuid.UUID(muayene_veri.randevu_id) if muayene_veri.randevu_id else None,
        oda_id=oda_id,
        sablon_id=uuid.UUID(muayene_veri.sablon_id),
        tani_kodu_icd10=muayene_veri.tani_kodu_icd10,
        hekim_notu=muayene_veri.hekim_notu,
        form_verisi=muayene_veri.form_verisi
    )
    
    db.add(yeni_muayene)
    await db.commit()
    await db.refresh(yeni_muayene)
    return yeni_muayene
