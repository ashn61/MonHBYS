import asyncio
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.yapilandirma import ayarlar
from app.modeller import Klinik, Kullanici, AnamnezSablonu, Hasta, Randevu, Oda
from app.modeller.kullanici import KullaniciRolu
from app.modeller.randevu import RandevuDurumu
from app.guvenlik.sifre_yonetici import sifre_hashle

engine = create_async_engine(ayarlar.VERITABANI_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def test_verisi_olustur():
    async with AsyncSessionLocal() as session:
        try:
            print("--- Test Verisi Oluşturma Başladı ---")
            
            # 1. Superadmin Oluştur
            super_admin = Kullanici(
                klinik_id=None,
                ad_soyad="Super Admin",
                eposta="admin@klinikbulut.com",
                sifre_hash=sifre_hashle("admin123"),
                rol=KullaniciRolu.super_admin,
            )
            session.add(super_admin)
            await session.commit()
            print(f"✅ Super Admin Oluşturuldu: {super_admin.eposta} / admin123")

            # 2. Klinik Oluştur (Farabi Tıp Merkezi)
            klinik = Klinik(
                hastane_kodu="FARABI_01",
                klinik_adi="Farabi Tıp Merkezi",
                brans="Genel Hastane",
                telefon="0212 555 5555",
            )
            session.add(klinik)
            await session.commit()
            await session.refresh(klinik)
            print(f"✅ Hastane Oluşturuldu: {klinik.klinik_adi} (Kodu: FARABI_01, Şifre: farabi123)")

            # 3. Hastane Yöneticisi (Klinik Admin)
            admin = Kullanici(
                klinik_id=klinik.id,
                ad_soyad="Farabi Yöneticisi",
                eposta="yonetim@farabi.com",
                kullanici_adi="FARABI_01",
                sifre_hash=sifre_hashle("farabi123"),
                rol=KullaniciRolu.klinik_admin,
            )
            
            # 4. Doktorlar (Nöroloji, Psikiyatri)
            doktor_noroloji = Kullanici(
                klinik_id=klinik.id,
                ad_soyad="Dr. Ali Vefa",
                eposta="drali@farabi.com",
                sifre_hash=sifre_hashle("123456"),
                rol=KullaniciRolu.doktor,
            )
            
            doktor_psikiyatri = Kullanici(
                klinik_id=klinik.id,
                ad_soyad="Dr. Ayşe Demir",
                eposta="drayse@farabi.com",
                sifre_hash=sifre_hashle("123456"),
                rol=KullaniciRolu.doktor,
            )

            # 5. Sekreter
            sekreter = Kullanici(
                klinik_id=klinik.id,
                ad_soyad="Sekreter Merve",
                eposta="merve@farabi.com",
                sifre_hash=sifre_hashle("123456"),
                rol=KullaniciRolu.sekreter,
            )

            session.add_all([admin, doktor_noroloji, doktor_psikiyatri, sekreter])
            await session.commit()
            await session.refresh(doktor_noroloji)
            await session.refresh(doktor_psikiyatri)
            print("✅ Hastane Personeli Oluşturuldu.")

            # 6. Odalar Oluştur
            oda1 = Oda(klinik_id=klinik.id, oda_kodu_adi="Oda 101 (Nöroloji)", aktif_mi=True)
            oda2 = Oda(klinik_id=klinik.id, oda_kodu_adi="Oda 102 (Psikiyatri)", aktif_mi=True)
            oda3 = Oda(klinik_id=klinik.id, oda_kodu_adi="Lazer Odası", aktif_mi=True)
            session.add_all([oda1, oda2, oda3])
            await session.commit()
            await session.refresh(oda1)
            await session.refresh(oda2)

            # Doktor-Oda Yetkilendirmeleri
            doktor_noroloji.odalar.append(oda1)
            doktor_psikiyatri.odalar.append(oda2)
            await session.commit()
            print("✅ Odalar ve Yetkilendirmeler Oluşturuldu.")

            # 7. Anamnez Şablonları
            sablon_noroloji = AnamnezSablonu(
                klinik_id=klinik.id,
                brans="Nöroloji",
                sablon_adi="Nörolojik Muayene Formu",
                sablon_semasi={
                    "alanlar": [
                        {"alan_adi": "sikayet", "etiket": "Ana Şikayet", "tip": "textarea", "zorunlu": True},
                        {"alan_adi": "agri_siddeti", "etiket": "Ağrı Şiddeti (0-10)", "tip": "number", "zorunlu": True, "min": 0, "max": 10},
                        {"alan_adi": "uyusma", "etiket": "Uyuşma Var Mı?", "tip": "checkbox", "zorunlu": False}
                    ]
                },
                versiyon=1
            )
            sablon_psikiyatri = AnamnezSablonu(
                klinik_id=klinik.id,
                brans="Psikiyatri",
                sablon_adi="Psikiyatri İlk Görüşme",
                sablon_semasi={
                    "alanlar": [
                        {"alan_adi": "ruh_hali", "etiket": "Genel Ruh Hali", "tip": "select", "zorunlu": True, "secenekler": ["İyi", "Depresif", "Kaygılı", "Karmaşık"]},
                        {"alan_adi": "uyku_duzeni", "etiket": "Uyku Düzeni", "tip": "text", "zorunlu": False},
                        {"alan_adi": "notlar", "etiket": "Görüşme Notları", "tip": "textarea", "zorunlu": True}
                    ]
                },
                versiyon=1
            )
            session.add_all([sablon_noroloji, sablon_psikiyatri])
            await session.commit()
            print("✅ Anamnez Şablonları Oluşturuldu.")

            # 8. Hastalar ve Randevular
            hastalar = [
                Hasta(klinik_id=klinik.id, ad="Can", soyad="Yılmaz", kimlik_no="10000000001", telefon="5001001001"),
                Hasta(klinik_id=klinik.id, ad="Deniz", soyad="Kaya", kimlik_no="10000000002", telefon="5001001002"),
                Hasta(klinik_id=klinik.id, ad="Elif", soyad="Çelik", kimlik_no="10000000003", telefon="5001001003"),
                Hasta(klinik_id=klinik.id, ad="Burak", soyad="Demir", kimlik_no="10000000004", telefon="5001001004"),
                Hasta(klinik_id=klinik.id, ad="Ayşe", soyad="Gül", kimlik_no="10000000005", telefon="5001001005")
            ]
            session.add_all(hastalar)
            await session.commit()
            
            for h in hastalar:
                await session.refresh(h)

            bugun = datetime.now()
            randevular = [
                Randevu(klinik_id=klinik.id, hasta_id=hastalar[0].id, hekim_id=doktor_noroloji.id, randevu_tarihi=bugun.replace(hour=9, minute=0), durum=RandevuDurumu.bekliyor),
                Randevu(klinik_id=klinik.id, hasta_id=hastalar[1].id, hekim_id=doktor_noroloji.id, randevu_tarihi=bugun.replace(hour=10, minute=0), durum=RandevuDurumu.bekliyor),
                Randevu(klinik_id=klinik.id, hasta_id=hastalar[2].id, hekim_id=doktor_psikiyatri.id, randevu_tarihi=bugun.replace(hour=11, minute=0), durum=RandevuDurumu.bekliyor),
                Randevu(klinik_id=klinik.id, hasta_id=hastalar[3].id, hekim_id=doktor_psikiyatri.id, randevu_tarihi=bugun.replace(hour=13, minute=0), durum=RandevuDurumu.bekliyor),
                Randevu(klinik_id=klinik.id, hasta_id=hastalar[4].id, hekim_id=doktor_noroloji.id, randevu_tarihi=bugun + timedelta(days=1), durum=RandevuDurumu.bekliyor),
            ]
            session.add_all(randevular)
            await session.commit()
            print("✅ Örnek Hastalar ve Randevular Oluşturuldu.")

            print("--- Test Verisi Başarıyla Tamamlandı ---")

        except Exception as e:
            print("❌ HATA: Test verisi oluşturulurken bir hata meydana geldi.")
            print(str(e))
            await session.rollback()

if __name__ == "__main__":
    asyncio.run(test_verisi_olustur())
