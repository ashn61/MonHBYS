"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { Building2, Users, UserCheck, Activity } from "lucide-react";

export default function SuperAdminDashboard() {
  const [klinikler, setKlinikler] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);

  useEffect(() => {
    async function veriGetir() {
      try {
        const veri = await apiIstegi("/api/v1/super-admin/klinikler");
        setKlinikler(veri || []);
      } catch (err) {
        console.error(err);
      } finally {
        setYukleniyor(false);
      }
    }
    veriGetir();
  }, []);

  const aktifSayisi = klinikler.filter((k) => k.durum === "aktif").length;
  const pasifSayisi = klinikler.filter((k) => k.durum === "pasif" || k.durum === "askida").length;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Süper Admin Paneli</h1>
        <p className="text-gray-500 text-sm">Sistem genelindeki kliniklerin ve istatistiklerin özeti</p>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Yükleniyor...</div>
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Toplam Klinik</p>
                <p className="text-3xl font-bold text-gray-900 mt-1">{klinikler.length}</p>
              </div>
              <div className="bg-blue-50 p-3 rounded-lg text-blue-600">
                <Building2 className="h-6 w-6" />
              </div>
            </div>

            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Aktif Klinikler</p>
                <p className="text-3xl font-bold text-emerald-600 mt-1">{aktifSayisi}</p>
              </div>
              <div className="bg-emerald-50 p-3 rounded-lg text-emerald-600">
                <UserCheck className="h-6 w-6" />
              </div>
            </div>

            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Pasif / Askıda</p>
                <p className="text-3xl font-bold text-amber-600 mt-1">{pasifSayisi}</p>
              </div>
              <div className="bg-amber-50 p-3 rounded-lg text-amber-600">
                <Activity className="h-6 w-6" />
              </div>
            </div>

            <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
              <div>
                <p className="text-sm font-medium text-gray-500">Sistem Durumu</p>
                <p className="text-lg font-bold text-emerald-600 mt-1">Sağlıklı 🟢</p>
              </div>
              <div className="bg-purple-50 p-3 rounded-lg text-purple-600">
                <Users className="h-6 w-6" />
              </div>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
            <h2 className="text-lg font-bold text-gray-900 mb-4">Son Eklenen Klinikler</h2>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-gray-600">
                <thead className="bg-gray-50 text-gray-700 font-semibold border-b">
                  <tr>
                    <th className="py-3 px-4">Hastane Kodu</th>
                    <th className="py-3 px-4">Klinik Adı</th>
                    <th className="py-3 px-4">Branş</th>
                    <th className="py-3 px-4">Telefon</th>
                    <th className="py-3 px-4">Durum</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {klinikler.slice(0, 5).map((k) => (
                    <tr key={k.id} className="hover:bg-gray-50">
                      <td className="py-3 px-4 font-mono font-medium text-blue-600">{k.hastane_kodu}</td>
                      <td className="py-3 px-4 font-medium text-gray-900">{k.klinik_adi}</td>
                      <td className="py-3 px-4">{k.brans}</td>
                      <td className="py-3 px-4">{k.telefon || "-"}</td>
                      <td className="py-3 px-4">
                        <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${
                          k.durum === "aktif" ? "bg-emerald-100 text-emerald-700" : "bg-amber-100 text-amber-700"
                        }`}>
                          {k.durum.toUpperCase()}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
