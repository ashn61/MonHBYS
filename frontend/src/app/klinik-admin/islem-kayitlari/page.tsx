"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { ShieldCheck, Calendar, User, FileText } from "lucide-react";

export default function KlinikAdminIslemKayitlari() {
  const [kayitlar, setKayitlar] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);

  useEffect(() => {
    async function kayitlariGetir() {
      try {
        const res = await apiIstegi("/api/v1/klinik-admin/islem-kayitlari");
        setKayitlar(res || []);
      } catch (err) {
        console.error(err);
      } finally {
        setYukleniyor(false);
      }
    }
    kayitlariGetir();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">KVKK İşlem Kayıtları (Audit Log)</h1>
        <p className="text-gray-500 text-sm">Hasta verisi erişimi, güncelleme ve silme hareketlerinin log dökümü</p>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Kayıtlar yükleniyor...</div>
      ) : (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 overflow-hidden">
          <table className="w-full text-left text-sm text-gray-600">
            <thead className="bg-gray-50 text-gray-700 font-semibold border-b">
              <tr>
                <th className="py-3.5 px-4">Tarih / Saat</th>
                <th className="py-3.5 px-4">İşlem Tipi</th>
                <th className="py-3.5 px-4">İşlem Detayı</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {kayitlar.length > 0 ? (
                kayitlar.map((k) => (
                  <tr key={k.id} className="hover:bg-gray-50">
                    <td className="py-3.5 px-4 font-mono text-xs text-gray-500">
                      {new Date(k.zaman).toLocaleString("tr-TR")}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className={`px-2.5 py-1 rounded-full text-xs font-bold ${
                        k.islem_tipi.includes("SILME") ? "bg-red-100 text-red-700" :
                        k.islem_tipi.includes("OLUSTURMA") ? "bg-emerald-100 text-emerald-700" :
                        k.islem_tipi.includes("GUNCELLEME") ? "bg-amber-100 text-amber-700" : "bg-blue-100 text-blue-700"
                      }`}>
                        {k.islem_tipi}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 font-medium text-gray-900">{k.detay || "-"}</td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={3} className="py-8 text-center text-gray-400 italic">
                    Henüz bir işlem kaydı tutulmadı.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
