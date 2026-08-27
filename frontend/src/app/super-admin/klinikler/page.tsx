"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { Plus, Building2, Calendar, CheckCircle2, XCircle, AlertCircle } from "lucide-react";

export default function SuperAdminKlinikler() {
  const [klinikler, setKlinikler] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [modalAcik, setModalAcik] = useState(false);
  const [formData, setFormData] = useState({
    hastane_kodu: "",
    ana_sifre: "",
    klinik_adi: "",
    brans: "",
    telefon: "",
    eposta: "",
  });
  const [hata, setHata] = useState("");

  const klinikleriGetir = async () => {
    try {
      const veri = await apiIstegi("/api/v1/super-admin/klinikler");
      setKlinikler(veri || []);
    } catch (err) {
      console.error(err);
    } finally {
      setYukleniyor(false);
    }
  };

  useEffect(() => {
    klinikleriGetir();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setHata("");
    try {
      await apiIstegi("/api/v1/super-admin/klinikler", {
        method: "POST",
        body: JSON.stringify(formData),
      });
      setModalAcik(false);
      setFormData({ hastane_kodu: "", ana_sifre: "", klinik_adi: "", brans: "", telefon: "", eposta: "" });
      klinikleriGetir();
    } catch (err: any) {
      setHata(err.message || "Klinik eklenirken bir hata oluştu.");
    }
  };

  const durumDegistir = async (id: string, yeniDurum: string) => {
    try {
      await apiIstegi(`/api/v1/super-admin/klinikler/${id}/durum`, {
        method: "PATCH",
        body: JSON.stringify({ durum: yeniDurum }),
      });
      klinikleriGetir();
    } catch (err: any) {
      alert(err.message || "Durum güncellenemedi.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Klinik & Hastane Yönetimi</h1>
          <p className="text-gray-500 text-sm">Sisteme yeni hastane ekleyin veya mevcut durumlarını yönetin</p>
        </div>
        <button
          onClick={() => setModalAcik(true)}
          className="flex items-center gap-2 bg-red-600 hover:bg-red-700 text-white font-medium px-4 py-2.5 rounded-lg shadow-sm transition-colors text-sm"
        >
          <Plus className="h-4 w-4" />
          Yeni Hastane / Klinik Ekle
        </button>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Klinikler yükleniyor...</div>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
          <table className="w-full text-left text-sm text-gray-600">
            <thead className="bg-gray-50 text-gray-700 font-semibold border-b">
              <tr>
                <th className="py-3.5 px-4">Hastane Kodu</th>
                <th className="py-3.5 px-4">Klinik Adı</th>
                <th className="py-3.5 px-4">Branş</th>
                <th className="py-3.5 px-4">Telefon</th>
                <th className="py-3.5 px-4">Durum</th>
                <th className="py-3.5 px-4 text-right">İşlemler</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {klinikler.map((k) => (
                <tr key={k.id} className="hover:bg-gray-50">
                  <td className="py-3.5 px-4 font-mono font-bold text-blue-600">{k.hastane_kodu}</td>
                  <td className="py-3.5 px-4 font-semibold text-gray-900">{k.klinik_adi}</td>
                  <td className="py-3.5 px-4">{k.brans}</td>
                  <td className="py-3.5 px-4">{k.telefon || "-"}</td>
                  <td className="py-3.5 px-4">
                    <span
                      className={`px-2.5 py-1 rounded-full text-xs font-bold ${
                        k.durum === "aktif"
                          ? "bg-emerald-100 text-emerald-800"
                          : k.durum === "pasif"
                          ? "bg-red-100 text-red-800"
                          : "bg-amber-100 text-amber-800"
                      }`}
                    >
                      {k.durum.toUpperCase()}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-right space-x-2">
                    {k.durum !== "aktif" && (
                      <button
                        onClick={() => durumDegistir(k.id, "aktif")}
                        className="px-2.5 py-1 text-xs font-semibold bg-emerald-50 text-emerald-600 hover:bg-emerald-100 rounded-md"
                      >
                        Aktif Et
                      </button>
                    )}
                    {k.durum !== "pasif" && (
                      <button
                        onClick={() => durumDegistir(k.id, "pasif")}
                        className="px-2.5 py-1 text-xs font-semibold bg-red-50 text-red-600 hover:bg-red-100 rounded-md"
                      >
                        Pasife Al
                      </button>
                    )}
                    {k.durum !== "askida" && (
                      <button
                        onClick={() => durumDegistir(k.id, "askida")}
                        className="px-2.5 py-1 text-xs font-semibold bg-amber-50 text-amber-600 hover:bg-amber-100 rounded-md"
                      >
                        Askıya Al
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Modal */}
      {modalAcik && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-xl space-y-4">
            <h2 className="text-xl font-bold text-gray-900">Yeni Hastane / Klinik Tanımla</h2>
            {hata && <div className="p-3 bg-red-50 text-red-600 text-sm rounded-lg">{hata}</div>}
            
            <form onSubmit={handleCreate} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Hastane Kodu (Benzersiz Master Kod)</label>
                <input
                  type="text"
                  required
                  placeholder="Örn: FARABI_01"
                  value={formData.hastane_kodu}
                  onChange={(e) => setFormData({ ...formData, hastane_kodu: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-red-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Klinik Master Şifresi</label>
                <input
                  type="password"
                  required
                  placeholder="••••••••"
                  value={formData.ana_sifre}
                  onChange={(e) => setFormData({ ...formData, ana_sifre: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-red-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Klinik / Hastane Adı</label>
                <input
                  type="text"
                  required
                  placeholder="Örn: Farabi Tıp Merkezi"
                  value={formData.klinik_adi}
                  onChange={(e) => setFormData({ ...formData, klinik_adi: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-red-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Ana Branş</label>
                <input
                  type="text"
                  required
                  placeholder="Örn: Genel Tıp, Nöroloji"
                  value={formData.brans}
                  onChange={(e) => setFormData({ ...formData, brans: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-red-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Telefon</label>
                <input
                  type="text"
                  placeholder="0212 555 1234"
                  value={formData.telefon}
                  onChange={(e) => setFormData({ ...formData, telefon: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-red-600"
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
                  className="px-4 py-2 text-sm font-medium bg-red-600 hover:bg-red-700 text-white rounded-lg"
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
