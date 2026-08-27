"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { Calendar, Plus, Clock, Check, X, UserCheck } from "lucide-react";

export default function SekreterRandevular() {
  const [randevular, setRandevular] = useState<any[]>([]);
  const [hastalar, setHastalar] = useState<any[]>([]);
  const [doktorlar, setDoktorlar] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [modalAcik, setModalAcik] = useState(false);
  const [formData, setFormData] = useState({
    hasta_id: "",
    hekim_id: "",
    randevu_tarihi: "",
    notlar: "",
  });
  const [hata, setHata] = useState("");

  const verileriGetir = async () => {
    try {
      const [randevuRes, hastaRes, hekimRes] = await Promise.all([
        apiIstegi("/api/randevular/").catch(() => []),
        apiIstegi("/api/hastalar/?boyut=100").catch(() => ({ hastalar: [] })),
        apiIstegi("/api/kullanicilar/hekimler").catch(() => []),
      ]);
      setRandevular(randevuRes || []);
      setHastalar(hastaRes?.hastalar || []);
      setDoktorlar(hekimRes || []);
    } catch (err) {
      console.error(err);
    } finally {
      setYukleniyor(false);
    }
  };

  useEffect(() => {
    verileriGetir();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setHata("");
    try {
      await apiIstegi("/api/randevular/", {
        method: "POST",
        body: JSON.stringify(formData),
      });
      setModalAcik(false);
      setFormData({ hasta_id: "", hekim_id: "", randevu_tarihi: "", notlar: "" });
      verileriGetir();
    } catch (err: any) {
      setHata(err.message || "Randevu eklenemedi.");
    }
  };

  const durumGuncelle = async (id: string, yeniDurum: string) => {
    try {
      await apiIstegi(`/api/randevular/${id}`, {
        method: "PUT",
        body: JSON.stringify({ durum: yeniDurum }),
      });
      verileriGetir();
    } catch (err: any) {
      alert(err.message || "Randevu durumu güncellenemedi.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Randevu Takvimi ve Yönetimi</h1>
          <p className="text-gray-500 text-sm">Günlük randevuları listeleyin ve hasta durumunu güncelleyin</p>
        </div>
        <button
          onClick={() => setModalAcik(true)}
          className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white font-medium px-4 py-2.5 rounded-lg shadow-sm transition-colors text-sm"
        >
          <Plus className="h-4 w-4" />
          Yeni Randevu Oluştur
        </button>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Randevular yükleniyor...</div>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
          <table className="w-full text-left text-sm text-gray-600">
            <thead className="bg-gray-50 text-gray-700 font-semibold border-b">
              <tr>
                <th className="py-3.5 px-4">Tarih / Saat</th>
                <th className="py-3.5 px-4">Hasta</th>
                <th className="py-3.5 px-4">Atanan Hekim</th>
                <th className="py-3.5 px-4">Durum</th>
                <th className="py-3.5 px-4 text-right">Durum Güncelle</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {randevular.length > 0 ? (
                randevular.map((r) => (
                  <tr key={r.id} className="hover:bg-gray-50">
                    <td className="py-3.5 px-4 font-mono font-medium text-gray-900">
                      {new Date(r.randevu_tarihi).toLocaleString("tr-TR")}
                    </td>
                    <td className="py-3.5 px-4 font-bold text-gray-900">
                      {r.hasta ? `${r.hasta.ad} ${r.hasta.soyad}` : "Hasta"}
                    </td>
                    <td className="py-3.5 px-4 font-medium text-purple-700">
                      {r.hekim ? r.hekim.ad_soyad : "Hekim"}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${
                        r.durum === "geldi" ? "bg-emerald-100 text-emerald-800" :
                        r.durum === "iptal" ? "bg-red-100 text-red-800" :
                        r.durum === "tamamlandi" ? "bg-blue-100 text-blue-800" : "bg-amber-100 text-amber-800"
                      }`}>
                        {r.durum.toUpperCase()}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-right space-x-1">
                      {r.durum !== "geldi" && (
                        <button
                          onClick={() => durumGuncelle(r.id, "geldi")}
                          className="px-2.5 py-1 text-xs font-semibold bg-emerald-50 text-emerald-600 hover:bg-emerald-100 rounded"
                        >
                          Geldi
                        </button>
                      )}
                      {r.durum !== "tamamlandi" && (
                        <button
                          onClick={() => durumGuncelle(r.id, "tamamlandi")}
                          className="px-2.5 py-1 text-xs font-semibold bg-blue-50 text-blue-600 hover:bg-blue-100 rounded"
                        >
                          Tamamlandı
                        </button>
                      )}
                      {r.durum !== "iptal" && (
                        <button
                          onClick={() => durumGuncelle(r.id, "iptal")}
                          className="px-2.5 py-1 text-xs font-semibold bg-red-50 text-red-600 hover:bg-red-100 rounded"
                        >
                          İptal Et
                        </button>
                      )}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-gray-400 italic">
                    Henüz kayıtlı randevu bulunmuyor.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal */}
      {modalAcik && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-xl space-y-4">
            <h2 className="text-xl font-bold text-gray-900">Yeni Randevu Kaydı</h2>
            {hata && <div className="p-3 bg-red-50 text-red-600 text-sm rounded-lg">{hata}</div>}
            
            <form onSubmit={handleCreate} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Hasta Seçin</label>
                <select
                  required
                  value={formData.hasta_id}
                  onChange={(e) => setFormData({ ...formData, hasta_id: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600"
                >
                  <option value="">Hasta seçiniz...</option>
                  {hastalar.map((h) => (
                    <option key={h.id} value={h.id}>
                      {h.ad} {h.soyad} ({h.kimlik_no})
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Hekim Seçin</label>
                <select
                  required
                  value={formData.hekim_id}
                  onChange={(e) => setFormData({ ...formData, hekim_id: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600"
                >
                  <option value="">Hekim seçiniz...</option>
                  {doktorlar.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.ad_soyad}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Randevu Tarih ve Saati</label>
                <input
                  type="datetime-local"
                  required
                  value={formData.randevu_tarihi}
                  onChange={(e) => setFormData({ ...formData, randevu_tarihi: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Randevu Notu</label>
                <textarea
                  placeholder="Ek notlar..."
                  value={formData.notlar}
                  onChange={(e) => setFormData({ ...formData, notlar: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600"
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
                  className="px-4 py-2 text-sm font-medium bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg"
                >
                  Kaydet
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
