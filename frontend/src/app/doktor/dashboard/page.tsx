"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { apiIstegi } from "@/lib/api-client";
import { DoorClosed, Calendar, User, ArrowRight, Stethoscope } from "lucide-react";

export default function DoktorDashboard() {
  const [odalar, setOdalar] = useState<any[]>([]);
  const [randevular, setRandevular] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);

  useEffect(() => {
    async function veriGetir() {
      try {
        const [odaRes, randevuRes] = await Promise.all([
          apiIstegi("/api/v1/doktor/odalar").catch(() => []),
          apiIstegi("/api/randevular/").catch(() => []),
        ]);
        setOdalar(odaRes || []);
        setRandevular(randevuRes || []);
      } catch (err) {
        console.error(err);
      } finally {
        setYukleniyor(false);
      }
    }
    veriGetir();
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Hekim Muayene Paneli</h1>
        <p className="text-gray-500 text-sm">Yetkili olduğunuz odalar ve bugünkü randevu listeniz</p>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Yükleniyor...</div>
      ) : (
        <>
          {/* Yetkili Odalar */}
          <div className="space-y-3">
            <h2 className="text-lg font-bold text-gray-800 flex items-center gap-2">
              <DoorClosed className="h-5 w-5 text-purple-600" />
              Yetkili Olduğunuz Odalar ({odalar.length})
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {odalar.map((oda) => (
                <div key={oda.id} className="bg-white p-5 rounded-xl border border-purple-100 shadow-sm flex items-center justify-between">
                  <div>
                    <h3 className="font-bold text-gray-900">{oda.oda_kodu_adi}</h3>
                    <p className="text-xs text-gray-500">{oda.aciklama || "Aktif Poliklinik"}</p>
                  </div>
                  <span className="px-2.5 py-1 bg-purple-50 text-purple-700 font-bold text-xs rounded-md">YETKİLİ</span>
                </div>
              ))}
            </div>
          </div>

          {/* Günlük Randevular */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 space-y-4">
            <h2 className="text-lg font-bold text-gray-900 flex items-center gap-2">
              <Calendar className="h-5 w-5 text-blue-600" />
              Bugünkü Randevularınız ({randevular.length})
            </h2>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm text-gray-600">
                <thead className="bg-gray-50 text-gray-700 font-semibold border-b">
                  <tr>
                    <th className="py-3 px-4">Saat / Tarih</th>
                    <th className="py-3 px-4">Hasta Adı Soyadı</th>
                    <th className="py-3 px-4">Durum</th>
                    <th className="py-3 px-4 text-right">İşlem</th>
                  </tr>
                </thead>
                <tbody className="divide-y">
                  {randevular.map((r) => (
                    <tr key={r.id} className="hover:bg-gray-50">
                      <td className="py-3 px-4 font-mono font-medium text-gray-700">
                        {new Date(r.randevu_tarihi).toLocaleTimeString("tr-TR", { hour: "2-digit", minute: "2-digit" })}
                      </td>
                      <td className="py-3 px-4 font-bold text-gray-900">
                        {r.hasta ? `${r.hasta.ad} ${r.hasta.soyad}` : "Hasta Bilgisi Alınıyor"}
                      </td>
                      <td className="py-3 px-4">
                        <span className="px-2.5 py-1 bg-amber-100 text-amber-800 text-xs font-bold rounded-full">
                          {r.durum.toUpperCase()}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-right">
                        <Link
                          href={`/doktor/muayene/${r.hasta_id}?randevu_id=${r.id}`}
                          className="inline-flex items-center gap-1.5 bg-purple-600 hover:bg-purple-700 text-white text-xs font-bold px-3 py-1.5 rounded-lg transition-colors"
                        >
                          <Stethoscope className="h-3.5 w-3.5" />
                          Muayeneye Başla
                          <ArrowRight className="h-3.5 w-3.5" />
                        </Link>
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
