"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { UserPlus, UserCheck, UserX } from "lucide-react";

export default function KlinikAdminPersonel() {
  const [personel, setPersonel] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [modalAcik, setModalAcik] = useState(false);
  const [formData, setFormData] = useState({
    ad_soyad: "",
    eposta: "",
    sifre: "",
    rol: "doktor",
  });
  const [hata, setHata] = useState("");

  const personelleriGetir = async () => {
    try {
      const veri = await apiIstegi("/api/v1/klinik-admin/personel");
      setPersonel(veri || []);
    } catch (err) {
      console.error(err);
    } finally {
      setYukleniyor(false);
    }
  };

  useEffect(() => {
    personelleriGetir();
  }, []);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setHata("");
    try {
      await apiIstegi("/api/v1/klinik-admin/personel", {
        method: "POST",
        body: JSON.stringify(formData),
      });
      setModalAcik(false);
      setFormData({ ad_soyad: "", eposta: "", sifre: "", rol: "doktor" });
      personelleriGetir();
    } catch (err: any) {
      setHata(err.message || "Personel eklenirken hata oluştu.");
    }
  };

  const durumDegistir = async (id: string, aktif_mi: boolean) => {
    try {
      await apiIstegi(`/api/kullanicilar/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ aktif_mi }),
      });
      personelleriGetir();
    } catch (err: any) {
      alert(err.message || "İşlem başarısız.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Personel Yönetimi</h1>
          <p className="text-gray-500 text-sm">Doktor, sekreter ve klinik admin hesaplarını yönetin</p>
        </div>
        <button
          onClick={() => setModalAcik(true)}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-medium px-4 py-2.5 rounded-lg shadow-sm transition-colors text-sm"
        >
          <UserPlus className="h-4 w-4" />
          Yeni Personel Ekle
        </button>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Personel yükleniyor...</div>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
          <table className="w-full text-left text-sm text-gray-600">
            <thead className="bg-gray-50 text-gray-700 font-semibold border-b">
              <tr>
                <th className="py-3.5 px-4">Ad Soyad</th>
                <th className="py-3.5 px-4">E-posta / Kullanıcı Adı</th>
                <th className="py-3.5 px-4">Rol</th>
                <th className="py-3.5 px-4">Durum</th>
                <th className="py-3.5 px-4 text-right">İşlem</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {personel.map((p) => (
                <tr key={p.id} className="hover:bg-gray-50">
                  <td className="py-3.5 px-4 font-semibold text-gray-900">{p.ad_soyad}</td>
                  <td className="py-3.5 px-4">{p.eposta || p.kullanici_adi || "-"}</td>
                  <td className="py-3.5 px-4">
                    <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${
                      p.rol === "doktor" ? "bg-purple-100 text-purple-700" :
                      p.rol === "sekreter" ? "bg-amber-100 text-amber-700" : "bg-blue-100 text-blue-700"
                    }`}>
                      {p.rol.toUpperCase()}
                    </span>
                  </td>
                  <td className="py-3.5 px-4">
                    <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${
                      p.aktif_mi ? "bg-emerald-100 text-emerald-700" : "bg-red-100 text-red-700"
                    }`}>
                      {p.aktif_mi ? "AKTİF" : "PASİF"}
                    </span>
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <button
                      onClick={() => durumDegistir(p.id, !p.aktif_mi)}
                      className={`px-3 py-1 rounded-md text-xs font-semibold ${
                        p.aktif_mi ? "bg-red-50 text-red-600 hover:bg-red-100" : "bg-emerald-50 text-emerald-600 hover:bg-emerald-100"
                      }`}
                    >
                      {p.aktif_mi ? "Pasife Al" : "Aktif Et"}
                    </button>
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
            <h2 className="text-xl font-bold text-gray-900">Yeni Personel Tanımla</h2>
            {hata && <div className="p-3 bg-red-50 text-red-600 text-sm rounded-lg">{hata}</div>}
            
            <form onSubmit={handleCreate} className="space-y-3">
              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Ad Soyad</label>
                <input
                  type="text"
                  required
                  placeholder="Dr. Ahmet Yılmaz"
                  value={formData.ad_soyad}
                  onChange={(e) => setFormData({ ...formData, ad_soyad: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">E-posta</label>
                <input
                  type="email"
                  required
                  placeholder="ahmet@klinik.com"
                  value={formData.eposta}
                  onChange={(e) => setFormData({ ...formData, eposta: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Şifre</label>
                <input
                  type="password"
                  required
                  placeholder="••••••••"
                  value={formData.sifre}
                  onChange={(e) => setFormData({ ...formData, sifre: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-gray-700 mb-1">Rol</label>
                <select
                  value={formData.rol}
                  onChange={(e) => setFormData({ ...formData, rol: e.target.value })}
                  className="w-full border rounded-lg p-2 text-sm outline-none focus:ring-2 focus:ring-blue-600"
                >
                  <option value="doktor">Doktor</option>
                  <option value="sekreter">Sekreter</option>
                  <option value="klinik_admin">Klinik Yöneticisi</option>
                </select>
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
    </div>
  );
}
