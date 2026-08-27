"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { Calendar, Users, DoorClosed } from "lucide-react";

export default function KlinikAdminDashboard() {
  const [personelSayisi, setPersonelSayisi] = useState(0);
  const [odaSayisi, setOdaSayisi] = useState(0);
  const [randevuSayisi, setRandevuSayisi] = useState(0);
  const [yukleniyor, setYukleniyor] = useState(true);

  useEffect(() => {
    async function veriGetir() {
      try {
        const [personeller, odalar, randevular] = await Promise.all([
          apiIstegi("/api/v1/klinik-admin/personel").catch(() => []),
          apiIstegi("/api/v1/klinik-admin/odalar").catch(() => []),
          apiIstegi("/api/randevular/").catch(() => []),
        ]);
        setPersonelSayisi(personeller.length || 0);
        setOdaSayisi(odalar.length || 0);
        setRandevuSayisi(randevular.length || 0);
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
        <h1 className="text-2xl font-bold text-gray-900">Hastane Yönetim Özeti</h1>
        <p className="text-gray-500 text-sm">Kliniğinizin günlük operasyonel durumu</p>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Yükleniyor...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-500">Aktif Personel</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">{personelSayisi}</p>
            </div>
            <div className="bg-blue-50 p-3 rounded-lg text-blue-600">
              <Users className="h-6 w-6" />
            </div>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-500">Oda / Poliklinik</p>
              <p className="text-3xl font-bold text-emerald-600 mt-1">{odaSayisi}</p>
            </div>
            <div className="bg-emerald-50 p-3 rounded-lg text-emerald-600">
              <DoorClosed className="h-6 w-6" />
            </div>
          </div>

          <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-500">Günlük Randevular</p>
              <p className="text-3xl font-bold text-purple-600 mt-1">{randevuSayisi}</p>
            </div>
            <div className="bg-purple-50 p-3 rounded-lg text-purple-600">
              <Calendar className="h-6 w-6" />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
