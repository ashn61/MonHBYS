"""
KlinikBulut - Kimlik Doğrulama API Endpoint'leri
Kullanıcı kayıt ve giriş (JWT token üretme) işlemleri.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.veritabani.baglanti import oturum_al
from app.modeller.kullanici import Kullanici, KullaniciRolu
from app.modeller.klinik import Klinik
from app.semalar.auth import TokenYaniti
from app.semalar.kullanici import KullaniciOlustur, KullaniciYanit
from app.guvenlik.sifre_yonetici import sifre_hashle, sifre_dogrula
from app.guvenlik.jwt_yonetici import token_olustur

router = APIRouter(prefix="/api/auth", tags=["Kimlik Doğrulama"])


@router.post(
    "/kayit",
    response_model=KullaniciYanit,
    status_code=status.HTTP_201_CREATED,
    summary="Yeni kullanıcı kaydı",
    description="Kliniğe bağlı yeni bir kullanıcı (hekim/asistan/yönetici) oluşturur.",
)
async def kullanici_kayit(
    veri: KullaniciOlustur,
    klinik_id: str,
    db: AsyncSession = Depends(oturum_al),
):
    """
    Yeni kullanıcı kaydı oluşturur.
    klinik_id query parameter olarak alınır.
    """
    # E-posta benzersizlik kontrolü
    mevcut = await db.execute(
        select(Kullanici).where(
            or_(
                Kullanici.eposta == veri.eposta,
                (Kullanici.kullanici_adi == veri.kullanici_adi) if veri.kullanici_adi else False
            )
        )
    )
    if mevcut.scalar_one_or_none() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu e-posta adresi zaten kayıtlı.",
        )

    # Klinik varlık kontrolü
    klinik_sorgu = await db.execute(
        select(Klinik).where(Klinik.id == klinik_id)
    )
    if klinik_sorgu.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Belirtilen klinik bulunamadı.",
        )

    # Kullanıcı oluştur
    yeni_kullanici = Kullanici(
        klinik_id=klinik_id,
        ad_soyad=veri.ad_soyad,
        eposta=veri.eposta,
        kullanici_adi=veri.kullanici_adi,
        sifre_hash=sifre_hashle(veri.sifre),
        rol=KullaniciRolu(veri.rol),
    )
    db.add(yeni_kullanici)
    await db.flush()
    await db.refresh(yeni_kullanici)

    return yeni_kullanici


@router.post(
    "/giris",
    response_model=TokenYaniti,
    summary="Kullanıcı girişi",
    description="E-posta ve şifre ile giriş yaparak JWT token alır.",
)
async def kullanici_giris(
    form_verisi: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(oturum_al),
):
    """
    E-posta (username alanı) ve şifre ile giriş yapar.
    Başarılı girişte JWT erişim token'ı döndürür.
    """
    # Kullanıcıyı e-posta veya kullanici_adi ile bul
    sorgu = select(Kullanici).where(
        or_(
            Kullanici.eposta == form_verisi.username,
            Kullanici.kullanici_adi == form_verisi.username
        )
    )
    sonuc = await db.execute(sorgu)
    kullanici = sonuc.scalar_one_or_none()

    if kullanici is None or not sifre_dogrula(form_verisi.password, kullanici.sifre_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-posta veya şifre hatalı.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not kullanici.aktif_mi:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kullanıcı hesabı deaktif edilmiş.",
        )

    # JWT token oluştur
    token = token_olustur(
        kullanici_id=kullanici.id,
        klinik_id=kullanici.klinik_id,
        rol=kullanici.rol.value,
        eposta=kullanici.eposta or kullanici.kullanici_adi or "",
    )

    return TokenYaniti(erisim_tokeni=token)
