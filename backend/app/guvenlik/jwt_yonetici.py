from datetime import datetime, timedelta
from jose import jwt
from app.yapilandirma import ayarlar

def token_olustur(kullanici_id: str, klinik_id: str, rol: str, eposta: str) -> str:
    """Belirtilen kullanıcı bilgileri için yeni bir JWT erişim token'ı oluşturur."""
    suresi = datetime.utcnow() + timedelta(minutes=ayarlar.JWT_SURE_DAKIKA)
    payload = {
        "sub": str(kullanici_id),
        "klinik_id": str(klinik_id),
        "rol": rol,
        "eposta": eposta,
        "exp": suresi
    }
    
    return jwt.encode(
        payload, 
        ayarlar.JWT_GIZLI_ANAHTAR, 
        algorithm=ayarlar.JWT_ALGORITMA
    )

def token_coz(token: str) -> dict:
    """JWT erişim token'ını çözer ve payload'ı döndürür."""
    try:
        payload = jwt.decode(
            token, 
            ayarlar.JWT_GIZLI_ANAHTAR, 
            algorithms=[ayarlar.JWT_ALGORITMA]
        )
        return payload
    except jwt.JWTError:
        return None
