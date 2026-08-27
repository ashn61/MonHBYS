"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { Plus, DoorClosed, ShieldCheck, CheckSquare, Square } from "lucide-react";

export default function KlinikAdminOdalar() {
  const [odalar, setOdalar] = useState<any[]>([]);
  const [doktorlar, setDoktorlar] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [modalAcik, setModalAcik] = useState(false);
  const [yetkiModalAcik, setYetkiModalAcik] = useState(false);
  const [seciliOda, setSeciliOda] = useState<any>(null);
  const [seciliDoktorIds, setSeciliDoktorIds] = useState<string[]>([]);
  const [odaFormData, setOdaFormData] = useState({ oda_kodu_adi: "", aciklama: "" });
  const [hata, setHata] = useState("");

  const verileriGetir = async () => {
    try {
      const [odaRes, kullaniciRes] = await Promise.all([
        apiIstegi("/api/v1/klinik-admin/odalar"),
        apiIstegi("/api/v1/klinik-admin/personel"),
      ]);
      setOdalar(odaRes || []);
      setDoktorlar((kullaniciRes || []).filter((k: any) => k.rol === "doktor"));
    } catch (err) {
      console.error(err);
    } finally {
      setYukleniyor(false);
    }
  };

  useEffect(() => {
    verileriGetir();
  }, []);

  const handleOdaCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setHata("");
    try {
      await apiIstegi("/api/v1/klinik-admin/odalar", {
        method: "POST",
        body: JSON.stringify(odaFormData),
      });
      setModalAcik(false);
      setOdaFormData({ oda_kodu_adi: "", aciklama: "" });
      verileriGetir();
    } catch (err: any) {
      setHata(err.message || "Oda oluşturulamadı.");
    }
  };

  const yetkiModalAc = (oda: any) => {
    setSeciliOda(oda);
    setSeciliDoktorIds((oda.yetkili_doktorlar || []).map((d: any) => d.id));
    setYetkiModalAcik(true);
  };

  const toggleDoktorSelect = (doktorId: string) => {
    if (seciliDoktorIds.includes(doktorId)) {
      setSeciliDoktorIds(seciliDoktorIds.filter((id) => id !== doktorId));
    } else {
      setSeciliDoktorIds([...seciliDoktorIds, doktorId]);
    }
  };

  const handleYetkiKaydet = async () => {
    try {
      await apiIstegi(`/api/v1/klinik-admin/odalar/${seciliOda.id}/doktor-ata`, {
        method: "POST",
        body: JSON.stringify({ doktor_idleri: seciliDoktorIds }),
      });
      setYetkiModalAcik(false);
      verileriGetir();
    } catch (err: any) {
      alert(err.message || "Yetkiler güncellenemedi.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Oda & Poliklinik Yönetimi</h1>
          <p className="text-gray-500 text-sm">Fiziksel odaları tanımlayın ve doktor yetkilerini belirleyin</p>
        </div>
        <button
          onClick={() => setModalAcik(true)}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-medium px-4 py-2.5 rounded-lg shadow-sm transition-colors text-sm"
        >
          <Plus className="h-4 w-4" />
          Yeni Oda Ekle
        </button>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Yükleniyor...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {odalar.map((oda) => (
            <div key={oda.id} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 space-y-4 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="font-bold text-lg text-gray-900 flex items-center gap-2">
                    <DoorClosed className="h-5 w-5 text-blue-600" />
                    {oda.oda_kodu_adi}
                  </span>
                  <span className="px-2 py-0.5 rounded text-xs font-semibold bg-emerald-50 text-emerald-700">
                    Aktif
                  </span>
                </div>
                <p className="text-sm text-gray-500">{oda.aciklama || "Açıklama belirtilmemiş."}</p>
                
                <div className="mt-4 border-t pt-3">
                  <p className="text-xs font-semibold text-gray-700 mb-2">Yetkili Doktorlar:</p>
                  <div className="flex flex-wrap gap-1">
                    {(oda.yetkili_doktorlar || []).length > 0 ? (
                      oda.yetkili_doktorlar.map((d: any) => (
                        <span key={d.id} className="px-2 py-1 bg-purple-50 text-purple-700 text-xs rounded-md font-medium">
                          {d.ad_soyad}
                        </span>
                      ))
                    ) : (
                      <span className="text-xs text-gray-400 italic">Yetkili doktor atanmadı</span>
                    )}
                  </div>
                </div>
              </div>

              <button
                onClick={() => yetkiModalAc(oda)}
                className="w-full mt-4 flex items-center justify-center gap-2 bg-gray-50 hover:bg-gray-100 text-gray-700 font-medium py-2 rounded-lg border text-sm transition-colors"
              >
                <ShieldCheck className="h-4 w-4 text-blue-600" />
                Doktor Yetkilerini Düzenle
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Oda Ekle Modal */}
      {modalAcik && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-xl space-y-4">
            <h2 className="text-xl font-bold text-gray-900">Yeni Oda / Poliklinik</h2>
            {hata && <div className="p-3 bg-red-50 text-red-600 text-sm rounded-lg">{hata}</div>}
            
            <form onSubmit={handleOdaCreate} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Oda Kodu / Adı</label>
                <input
                  type="text"
                  required
                  placeholder="Örn: Oda 101 - Nöroloji"
                  value={odaFormData.oda_kodu_adi}
                  onChange={(e) => setOdaFormData({ ...odaFormData, oda_kodu_adi: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Açıklama</label>
                <textarea
                  placeholder="Oda hakkındaki ayrıntılar..."
                  value={odaFormData.aciklama}
                  onChange={(e) => setOdaFormData({ ...odaFormData, aciklama: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setModalAcik(false)}
                  className="px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-100 rounded-lg"
                >
                  İptal
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-sm font-medium bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
                >
                  Kaydet
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Doktor-Oda Yetki Multi-Select Modal */}
      {yetkiModalAcik && seciliOda && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-xl space-y-4">
            <h2 className="text-xl font-bold text-gray-900">
              Doktor Yetkilendirme: <span className="text-blue-600">{seciliOda.oda_kodu_adi}</span>
            </h2>
            <p className="text-xs text-gray-500">Bu odaya erişebilecek ve randevu alabilecek doktorları seçin:</p>
            
            <div className="max-h-60 overflow-y-auto divide-y border rounded-lg p-2 space-y-1">
              {doktorlar.map((doktor) => {
                const secili = seciliDoktorIds.includes(doktor.id);
                return (
                  <div
                    key={doktor.id}
                    onClick={() => toggleDoktorSelect(doktor.id)}
                    className="flex items-center justify-between p-2 hover:bg-gray-50 rounded cursor-pointer"
                  >
                    <span className="text-sm font-medium text-gray-800">{doktor.ad_soyad}</span>
                    {secili ? (
                      <CheckSquare className="h-5 w-5 text-blue-600" />
                    ) : (
                      <Square className="h-5 w-5 text-gray-300" />
                    )}
                  </div>
                );
              })}
            </div>

            <div className="flex justify-end gap-2 pt-3">
              <button
                type="button"
                onClick={() => setYetkiModalAcik(false)}
                className="px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-100 rounded-lg"
              >
                İptal
              </button>
              <button
                type="button"
                onClick={handleYetkiKaydet}
                className="px-4 py-2 text-sm font-medium bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
              >
                Kaydet
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
