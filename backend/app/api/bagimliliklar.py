"""
KlinikBulut - API Bağımlılıkları (Dependencies)
Mevcut kullanıcıyı çözümleyen ve yetkilendirme yapan ortak bağımlılıklar.
"""

import uuid
from typing import List

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.veritabani.baglanti import oturum_al
from app.modeller.kullanici import Kullanici
from app.guvenlik.jwt_yonetici import token_coz

# OAuth2 şeması - Swagger UI'da "Authorize" butonunu etkinleştirir
oauth2_semasi = OAuth2PasswordBearer(tokenUrl="/api/auth/giris")


async def mevcut_kullanici_al(
    token: str = Depends(oauth2_semasi),
    db: AsyncSession = Depends(oturum_al),
) -> Kullanici:
    """
    JWT token'ından mevcut kullanıcıyı çözer ve veritabanından getirir.
    Tüm korumalı endpoint'lerde dependency olarak kullanılır.
    
    Raises:
        HTTPException 401: Token geçersiz, süresi dolmuş veya kullanıcı bulunamadı.
        HTTPException 403: Kullanıcı hesabı deaktif edilmiş.
    """
    kimlik_dogrulama_hatasi = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Kimlik doğrulama başarısız. Geçersiz veya süresi dolmuş token.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        yukle = token_coz(token)
        kullanici_id_str = yukle.get("sub")
        if kullanici_id_str is None:
            raise kimlik_dogrulama_hatasi
        kullanici_id = uuid.UUID(kullanici_id_str)
    except (JWTError, ValueError):
        raise kimlik_dogrulama_hatasi
    
    # Kullanıcıyı veritabanından getir (kliniği ve odaları ile birlikte)
    sorgu = (
        select(Kullanici)
        .options(
            selectinload(Kullanici.klinik),
            selectinload(Kullanici.odalar)
        )
        .where(Kullanici.id == kullanici_id)
    )
    sonuc = await db.execute(sorgu)
    kullanici = sonuc.scalar_one_or_none()
    
    if kullanici is None:
        raise kimlik_dogrulama_hatasi
    
    if not kullanici.aktif_mi:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kullanıcı hesabı deaktif edilmiş.",
        )
    
    return kullanici


def rol_gerekli(izinli_roller: List[str]):
    """
    Belirli rollere sahip kullanıcıları yetkilendiren dependency factory.
    
    Kullanım:
        @router.get("/", dependencies=[Depends(rol_gerekli(["yonetici"]))])
        async def sadece_yoneticiler():
            ...
    """
    async def rol_kontrolu(
        kullanici: Kullanici = Depends(mevcut_kullanici_al),
    ) -> Kullanici:
        if kullanici.rol.value not in izinli_roller:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Bu işlem için gerekli rol: {', '.join(izinli_roller)}. "
                       f"Mevcut rolünüz: {kullanici.rol.value}",
            )
        return kullanici
    
    return rol_kontrolu


async def abonelik_kontrolu(
    kullanici: Kullanici = Depends(mevcut_kullanici_al)
) -> Kullanici:
    """
    Süper admin hariç tüm kullanıcıların bağlı olduğu kliniğin 
    aktif olup olmadığını ve abonelik süresini kontrol eder.
    """
    if kullanici.rol.value == "super_admin":
        return kullanici
        
    if not kullanici.klinik:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Kullanıcının bağlı olduğu bir klinik bulunamadı."
        )
        
    klinik = kullanici.klinik
    
    if klinik.durum.value != "aktif":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Klinik hesabı aktif değil. Mevcut durum: {klinik.durum.value}"
        )
        
    if klinik.abonelik_bitis_tarihi and klinik.abonelik_bitis_tarihi < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Klinik abonelik süresi dolmuştur. Lütfen sistem yöneticisi ile iletişime geçin."
        )
        
    return kullanici


def oda_yetkisi_dogrula():
    """
    Kullanıcının (özellikle doktorların) belirtilen odaya 
    erişim yetkisi olup olmadığını kontrol eder.
    """
    async def yetki_kontrolu(
        oda_id: uuid.UUID,
        kullanici: Kullanici = Depends(abonelik_kontrolu),
    ) -> uuid.UUID:
        # Super admin ve Klinik admin tüm odalara erişebilir
        if kullanici.rol.value in ["super_admin", "klinik_admin"]:
            return oda_id
            
        # Sekreterler de şimdilik genel yetkili olabilir (veya kısıtlanabilir)
        if kullanici.rol.value == "sekreter":
            return oda_id
            
        # Doktorların atanmış odalarını kontrol et
        yetkili_oda_idleri = [oda.id for oda in kullanici.odalar]
        if oda_id not in yetkili_oda_idleri:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Bu odada işlem yapma yetkiniz bulunmuyor."
            )
            
        return oda_id
        
    return yetki_kontrolu

