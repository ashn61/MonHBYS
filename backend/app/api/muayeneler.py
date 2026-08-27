"""
KlinikBulut - Muayene (Protokol) API Endpoint'leri
Dinamik anamnez formu ile muayene kaydı oluşturma ve yönetimi.
"""

import uuid
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import io

from app.veritabani.baglanti import oturum_al
from app.modeller.muayene import Muayene
from app.modeller.hasta import Hasta
from app.modeller.anamnez_sablonu import AnamnezSablonu
from app.modeller.kullanici import Kullanici
from app.semalar.muayene import MuayeneOlustur, MuayeneGuncelle, MuayeneYanit
from app.api.bagimliliklar import mevcut_kullanici_al

router = APIRouter(prefix="/api/muayeneler", tags=["Muayeneler"])


@router.post(
    "/",
    response_model=MuayeneYanit,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni muayene kaydı oluştur",
)
async def muayene_olustur(
    veri: MuayeneOlustur,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Dinamik anamnez formu ile yeni bir muayene kaydı oluşturur.
    form_verisi, seçilen şablondaki alan adlarına karşılık gelen yanıtları içerir.
    Zorunlu alan kontrolü yapılır.
    """
    hasta_uuid = uuid.UUID(veri.hasta_id) if isinstance(veri.hasta_id, str) else veri.hasta_id
    sablon_uuid = uuid.UUID(veri.sablon_id) if isinstance(veri.sablon_id, str) else veri.sablon_id
    hekim_uuid = uuid.UUID(veri.hekim_id) if isinstance(veri.hekim_id, str) else veri.hekim_id
    randevu_uuid = uuid.UUID(veri.randevu_id) if veri.randevu_id and isinstance(veri.randevu_id, str) else veri.randevu_id

    # Hasta varlık kontrolü
    hasta_sorgu = await db.execute(
        select(Hasta).where(
            Hasta.id == hasta_uuid,
            Hasta.klinik_id == kullanici.klinik_id,
        )
    )
    if hasta_sorgu.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hasta bulunamadı veya bu kliniğe ait değil.",
        )

    # Şablon varlık kontrolü
    sablon_sorgu = await db.execute(
        select(AnamnezSablonu).where(AnamnezSablonu.id == sablon_uuid)
    )
    sablon = sablon_sorgu.scalar_one_or_none()
    if sablon is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Anamnez şablonu bulunamadı.",
        )

    if not sablon.aktif_mi:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Seçilen anamnez şablonu aktif değil.",
        )

    # Zorunlu alanların doldurulup doldurulmadığını kontrol et
    sablon_alanlari = sablon.sablon_semasi.get("alanlar", [])
    eksik_alanlar = []
    for alan in sablon_alanlari:
        if alan.get("zorunlu", False):
            alan_adi = alan.get("alan_adi")
            if alan_adi not in veri.form_verisi or veri.form_verisi[alan_adi] is None:
                eksik_alanlar.append(alan.get("etiket", alan_adi))

    if eksik_alanlar:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Zorunlu alanlar eksik: {', '.join(eksik_alanlar)}",
        )

    yeni_muayene = Muayene(
        klinik_id=kullanici.klinik_id,
        hasta_id=hasta_uuid,
        hekim_id=hekim_uuid,
        randevu_id=randevu_uuid,
        sablon_id=sablon_uuid,
        tani_kodu_icd10=veri.tani_kodu_icd10,
        hekim_notu=veri.hekim_notu,
        form_verisi=veri.form_verisi,
    )
    db.add(yeni_muayene)
    await db.flush()
    await db.refresh(yeni_muayene)
    return yeni_muayene


@router.get(
    "/hasta/{hasta_id}",
    response_model=List[MuayeneYanit],
    summary="Hasta muayene geçmişi (timeline)",
)
async def hasta_muayene_gecmisi(
    hasta_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """
    Belirtilen hastanın tüm muayene geçmişini zaman sırasına göre döndürür.
    Hasta zaman tüneli (timeline) görünümü için kullanılır.
    """
    # Hasta varlık kontrolü
    hasta_sorgu = await db.execute(
        select(Hasta).where(
            Hasta.id == hasta_id,
            Hasta.klinik_id == kullanici.klinik_id,
        )
    )
    if hasta_sorgu.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hasta bulunamadı.",
        )

    sorgu = select(Muayene).where(
        Muayene.hasta_id == hasta_id,
        Muayene.klinik_id == kullanici.klinik_id,
    ).order_by(Muayene.olusturma_tarihi.desc())

    sonuc = await db.execute(sorgu)
    muayeneler = sonuc.scalars().all()
    return muayeneler


@router.get(
    "/{muayene_id}",
    response_model=MuayeneYanit,
    summary="Muayene detayını getir",
)
async def muayene_detay(
    muayene_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Belirtilen muayene kaydının detayını döndürür."""
    sorgu = select(Muayene).where(
        Muayene.id == muayene_id,
        Muayene.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    muayene = sonuc.scalar_one_or_none()

    if muayene is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Muayene kaydı bulunamadı.",
        )
    return muayene


@router.put(
    "/{muayene_id}",
    response_model=MuayeneYanit,
    summary="Muayene kaydını güncelle",
)
async def muayene_guncelle(
    muayene_id: uuid.UUID,
    veri: MuayeneGuncelle,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Muayene kaydını günceller (tanı, not, form verisi)."""
    sorgu = select(Muayene).where(
        Muayene.id == muayene_id,
        Muayene.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    muayene = sonuc.scalar_one_or_none()

    if muayene is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Muayene kaydı bulunamadı.",
        )
        
    if muayene.kilitli_mi:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bu muayene kilitlenmiş (tamamlanmış) olduğundan değiştirilemez.",
        )

    guncelleme_verileri = veri.model_dump(exclude_unset=True)
    for alan, deger in guncelleme_verileri.items():
        setattr(muayene, alan, deger)

    await db.flush()
    await db.refresh(muayene)
    return muayene


@router.post(
    "/{muayene_id}/kilitle",
    response_model=MuayeneYanit,
    summary="Muayeneyi kilitle (Tamamla)",
)
async def muayene_kilitle(
    muayene_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Hekim işlemi bitirdiğinde muayene verisini kilitler ve tahrifatı engeller."""
    sorgu = select(Muayene).where(
        Muayene.id == muayene_id,
        Muayene.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    muayene = sonuc.scalar_one_or_none()

    if muayene is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Muayene bulunamadı.")
        
    muayene.kilitli_mi = True
    await db.commit()
    await db.refresh(muayene)
    return muayene


@router.get(
    "/{muayene_id}/pdf",
    summary="Muayene PDF Çıktısı Al",
    response_class=Response,
)
async def muayene_pdf(
    muayene_id: uuid.UUID,
    kullanici: Kullanici = Depends(mevcut_kullanici_al),
    db: AsyncSession = Depends(oturum_al),
):
    """Doldurulan anamnez, ICD-10 tanıları ve hekim notunu içeren PDF üretir."""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
    except ImportError:
        raise HTTPException(status_code=500, detail="PDF kütüphanesi (reportlab) kurulu değil.")

    # Muayene ve hastayı getir
    sorgu = select(Muayene).where(
        Muayene.id == muayene_id,
        Muayene.klinik_id == kullanici.klinik_id,
    )
    sonuc = await db.execute(sorgu)
    muayene = sonuc.scalar_one_or_none()

    if not muayene:
        raise HTTPException(status_code=404, detail="Muayene bulunamadı.")
        
    # Hasta bilgisi (ilişki yüklü gelmediyse manuel çekilebilir ama lazy='selectin' var)
    # Varsayalım ki hasta bilgisine `muayene.hasta` ile erişebiliyoruz veya db'den çekelim
    hasta_sorgu = await db.execute(select(Hasta).where(Hasta.id == muayene.hasta_id))
    hasta = hasta_sorgu.scalar_one_or_none()
    hasta_adi = f"{hasta.ad} {hasta.soyad}" if hasta else "Bilinmeyen Hasta"

    # PDF Üretimi
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Başlık
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "KlinikBulut Muayene Ozeti (Epikriz)")

    # Hasta Bilgileri
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 80, f"Hasta Adi: {hasta_adi}")
    c.drawString(50, height - 100, f"Tarih: {muayene.olusturma_tarihi.strftime('%Y-%m-%d %H:%M')}")
    c.drawString(50, height - 120, f"Tani Kodu (ICD-10): {muayene.tani_kodu_icd10 or 'Belirtilmemis'}")

    # Hekim Notu
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 150, "Hekim Notu:")
    c.setFont("Helvetica", 11)
    # Basit kelime kaydırma olmadan doğrudan yazdırıyoruz (basit demo için)
    y = height - 170
    hekim_notu_lines = str(muayene.hekim_notu or "Not girilmemis.").split('\n')
    for satir in hekim_notu_lines:
        c.drawString(50, y, satir[:100]) # uzunsa kesiyoruz basitlik için
        y -= 15

    # Anamnez (Form Verisi)
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Anamnez Form Verileri:")
    c.setFont("Helvetica", 11)
    y -= 20
    
    for key, value in (muayene.form_verisi or {}).items():
        if y < 50:
            c.showPage()
            y = height - 50
        c.drawString(50, y, f"{key}: {value}")
        y -= 15

    c.save()
    pdf_bytes = buffer.getvalue()
    buffer.close()

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=epikriz_{muayene_id}.pdf"
        }
    )
