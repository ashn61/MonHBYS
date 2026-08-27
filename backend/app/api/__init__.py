"""
KlinikBulut - API Paketi
Tüm router'ları toplu olarak dışa aktarır.
"""

from app.api.auth import router as auth_router
from app.api.kullanicilar import router as kullanicilar_router
from app.api.klinikler import router as klinikler_router
from app.api.hastalar import router as hastalar_router
from app.api.anamnez_sablonlari import router as anamnez_sablonlari_router
from app.api.randevular import router as randevular_router
from app.api.muayeneler import router as muayeneler_router

from app.api.v1.super_admin import router as super_admin_router
from app.api.v1.klinik_admin import router as klinik_admin_router
from app.api.v1.doktor import router as doktor_router

# Tüm router'ları bir listede topla - ana_uygulama.py'de döngüyle eklenir
tum_routerlar = [
    auth_router,
    kullanicilar_router,
    klinikler_router,
    hastalar_router,
    anamnez_sablonlari_router,
    randevular_router,
    muayeneler_router,
    super_admin_router,
    klinik_admin_router,
    doktor_router,
]
