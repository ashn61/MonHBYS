"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { UserPlus, Search, AlertCircle, Edit, Trash2 } from "lucide-react";

export default function SekreterHastalar() {
  const [hastalar, setHastalar] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [arama, setArama] = useState("");
  
  // Ekleme Modalı
  const [modalAcik, setModalAcik] = useState(false);
  const [formData, setFormData] = useState({ ad: "", soyad: "", kimlik_no: "", telefon: "" });
  const [hata, setHata] = useState("");

  // Düzenleme Modalı
  const [duzenleModalAcik, setDuzenleModalAcik] = useState(false);
  const [duzenlenecekHasta, setDuzenlenecekHasta] = useState<any>(null);
  const [duzenleFormData, setDuzenleFormData] = useState({ ad: "", soyad: "", kimlik_no: "", telefon: "" });
  const [duzenleHata, setDuzenleHata] = useState("");

  const hastalariGetir = async (aramaMetni = "") => {
    try {
      const url = aramaMetni ? `/api/hastalar/?arama=${aramaMetni}` : "/api/hastalar/";
      const res = await apiIstegi(url);
      setHastalar(res?.hastalar || []);
    } catch (err) {
      console.error(err);
    } finally {
      setYukleniyor(false);
    }
  };

  useEffect(() => {
    hastalariGetir();
  }, []);

  const handleArama = (e: React.FormEvent) => {
    e.preventDefault();
    hastalariGetir(arama);
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setHata("");
    try {
      await apiIstegi("/api/hastalar/", {
        method: "POST",
        body: JSON.stringify(formData),
      });
      setModalAcik(false);
      setFormData({ ad: "", soyad: "", kimlik_no: "", telefon: "" });
      hastalariGetir();
    } catch (err: any) {
      setHata(err.message || "Mükerrer hasta kaydı engellendi.");
    }
  };

  const handleDuzenleAc = (hasta: any) => {
    setDuzenlenecekHasta(hasta);
    setDuzenleFormData({
      ad: hasta.ad,
      soyad: hasta.soyad,
      kimlik_no: hasta.kimlik_no,
      telefon: hasta.telefon || "",
    });
    setDuzenleHata("");
    setDuzenleModalAcik(true);
  };

  const handleDuzenleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setDuzenleHata("");
    try {
      await apiIstegi(`/api/hastalar/${duzenlenecekHasta.id}`, {
        method: "PUT",
        body: JSON.stringify(duzenleFormData),
      });
      setDuzenleModalAcik(false);
      hastalariGetir();
    } catch (err: any) {
      setDuzenleHata(err.message || "Hasta güncellenirken hata oluştu.");
    }
  };

  const handleSil = async (id: string, adSoyad: string) => {
    if (!confirm(`${adSoyad} isimli hastayı silmek istediğinize emin misiniz?`)) return;
    try {
      await apiIstegi(`/api/hastalar/${id}`, {
        method: "DELETE",
      });
      hastalariGetir();
    } catch (err: any) {
      alert(err.message || "Hasta silinemedi.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Hasta Kayıt & Protokol İşlemleri</h1>
          <p className="text-gray-500 text-sm">Hasta arama, kayıt, düzenleme ve silme ekranı</p>
        </div>
        <button
          onClick={() => { setModalAcik(true); setHata(""); }}
          className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white font-medium px-4 py-2.5 rounded-lg shadow-sm transition-colors text-sm"
        >
          <UserPlus className="h-4 w-4" />
          Yeni Hasta Kaydet
        </button>
      </div>

      {/* Arama Barı */}
      <form onSubmit={handleArama} className="flex gap-2">
        <div className="relative flex-1">
          <Search className="h-5 w-5 text-gray-400 absolute left-3 top-3" />
          <input
            type="text"
            placeholder="Ad, soyad veya T.C. Kimlik / Pasaport No ile ara..."
            value={arama}
            onChange={(e) => setArama(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 border rounded-lg text-sm outline-none focus:ring-2 focus:ring-emerald-600 bg-white"
          />
        </div>
        <button type="submit" className="px-5 py-2.5 bg-gray-800 text-white font-medium rounded-lg text-sm hover:bg-gray-900">
          Ara
        </button>
      </form>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Hastalar yükleniyor...</div>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
          <table className="w-full text-left text-sm text-gray-600">
            <thead className="bg-gray-50 text-gray-700 font-semibold border-b">
              <tr>
                <th className="py-3.5 px-4">T.C. / Kimlik No</th>
                <th className="py-3.5 px-4">Hasta Adı Soyadı</th>
                <th className="py-3.5 px-4">Telefon</th>
                <th className="py-3.5 px-4">Kayıt Tarihi</th>
                <th className="py-3.5 px-4 text-right">İşlemler</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {hastalar.map((h) => (
                <tr key={h.id} className="hover:bg-gray-50">
                  <td className="py-3.5 px-4 font-mono font-bold text-blue-600">{h.kimlik_no}</td>
                  <td className="py-3.5 px-4 font-bold text-gray-900">{h.ad} {h.soyad}</td>
                  <td className="py-3.5 px-4 font-mono">{h.telefon || "-"}</td>
                  <td className="py-3.5 px-4 text-xs text-gray-500">
                    {new Date(h.olusturma_tarihi).toLocaleDateString("tr-TR")}
                  </td>
                  <td className="py-3.5 px-4 text-right space-x-2">
                    <button
                      onClick={() => handleDuzenleAc(h)}
                      className="p-1.5 bg-blue-50 text-blue-600 hover:bg-blue-100 rounded-md"
                      title="Hasta Düzenle"
                    >
                      <Edit className="h-4 w-4" />
                    </button>
                    <button
                      onClick={() => handleSil(h.id, `${h.ad} ${h.soyad}`)}
                      className="p-1.5 bg-red-50 text-red-600 hover:bg-red-100 rounded-md"
                      title="Hasta Sil"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Yeni Hasta Ekle Modal */}
      {modalAcik && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-xl space-y-4">
            <h2 className="text-xl font-bold text-gray-900">Yeni Hasta Kayıt Formu</h2>
            
            {hata && (
              <div className="p-3 bg-red-50 border border-red-200 text-red-700 text-xs rounded-lg flex items-start gap-2">
                <AlertCircle className="h-5 w-5 text-red-600 shrink-0 mt-0.5" />
                <div>
                  <strong className="font-bold block">Mükerrer Kayıt Uyarısı!</strong>
                  {hata}
                </div>
              </div>
            )}
            
            <form onSubmit={handleCreate} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">T.C. Kimlik / Pasaport No</label>
                <input
                  type="text"
                  required
                  placeholder="11 haneli T.C. kimlik numarası"
                  value={formData.kimlik_no}
                  onChange={(e) => setFormData({ ...formData, kimlik_no: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600 font-mono"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1">Ad</label>
                  <input
                    type="text"
                    required
                    placeholder="Ahmet"
                    value={formData.ad}
                    onChange={(e) => setFormData({ ...formData, ad: e.target.value })}
                    className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1">Soyad</label>
                  <input
                    type="text"
                    required
                    placeholder="Yılmaz"
                    value={formData.soyad}
                    onChange={(e) => setFormData({ ...formData, soyad: e.target.value })}
                    className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Telefon Numarası</label>
                <input
                  type="text"
                  required
                  placeholder="0555 111 2233"
                  value={formData.telefon}
                  onChange={(e) => setFormData({ ...formData, telefon: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-emerald-600 font-mono"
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

      {/* Hasta Düzenle Modal */}
      {duzenleModalAcik && duzenlenecekHasta && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl max-w-md w-full p-6 shadow-xl space-y-4">
            <h2 className="text-xl font-bold text-gray-900">Hasta Bilgilerini Düzenle</h2>
            
            {duzenleHata && (
              <div className="p-3 bg-red-50 border border-red-200 text-red-700 text-xs rounded-lg">
                {duzenleHata}
              </div>
            )}
            
            <form onSubmit={handleDuzenleSubmit} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">T.C. Kimlik / Pasaport No</label>
                <input
                  type="text"
                  required
                  value={duzenleFormData.kimlik_no}
                  onChange={(e) => setDuzenleFormData({ ...duzenleFormData, kimlik_no: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600 font-mono"
                />
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1">Ad</label>
                  <input
                    type="text"
                    required
                    value={duzenleFormData.ad}
                    onChange={(e) => setDuzenleFormData({ ...duzenleFormData, ad: e.target.value })}
                    className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-700 mb-1">Soyad</label>
                  <input
                    type="text"
                    required
                    value={duzenleFormData.soyad}
                    onChange={(e) => setDuzenleFormData({ ...duzenleFormData, soyad: e.target.value })}
                    className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Telefon Numarası</label>
                <input
                  type="text"
                  required
                  value={duzenleFormData.telefon}
                  onChange={(e) => setDuzenleFormData({ ...duzenleFormData, telefon: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600 font-mono"
                />
              </div>

              <div className="flex justify-end gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setDuzenleModalAcik(false)}
                  className="px-4 py-2 text-sm font-medium text-gray-600 hover:bg-gray-100 rounded-lg"
                >
                  İptal
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 text-sm font-medium bg-blue-600 hover:bg-blue-700 text-white rounded-lg"
                >
                  Güncelle
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
