"use client";

import React, { useEffect, useState } from "react";
import { useParams, useSearchParams } from "next/navigation";
import { apiIstegi } from "@/lib/api-client";
import { Stethoscope, Lock, FileDown, ArrowLeft } from "lucide-react";
import Link from "next/link";

export default function DoktorMuayeneSayfasi() {
  const params = useParams();
  const searchParams = useSearchParams();
  const hasta_id = params.hasta_id as string;
  const randevu_id = searchParams.get("randevu_id");

  const [hasta, setHasta] = useState<any>(null);
  const [sablonlar, setSablonlar] = useState<any[]>([]);
  const [seciliSablon, setSeciliSablon] = useState<any>(null);
  const [formVerisi, setFormVerisi] = useState<Record<string, any>>({});
  const [taniKodu, setTaniKodu] = useState("G44.2 (Gerilim Tipi Baş Ağrısı)");
  const [hekimNotu, setHekimNotu] = useState("");
  const [muayeneId, setMuayeneId] = useState<string | null>(null);
  const [kilitli, setKilitli] = useState(false);
  const [yukleniyor, setYukleniyor] = useState(true);

  useEffect(() => {
    async function verileriGetir() {
      try {
        const [hastaRes, sablonRes] = await Promise.all([
          apiIstegi(`/api/hastalar/${hasta_id}`).catch(() => null),
          apiIstegi("/api/anamnez-sablonlari/").catch(() => []),
        ]);
        setHasta(hastaRes);
        setSablonlar(sablonRes || []);
        if (sablonRes && sablonRes.length > 0) {
          setSeciliSablon(sablonRes[0]);
        }
      } catch (err) {
        console.error(err);
      } finally {
        setYukleniyor(false);
      }
    }
    verileriGetir();
  }, [hasta_id]);

  const handleFormChange = (key: string, val: any) => {
    if (kilitli) return;
    setFormVerisi({ ...formVerisi, [key]: val });
  };

  const muayeneKaydet = async () => {
    if (!seciliSablon) return alert("Lütfen bir anamnez şablonu seçin.");

    try {
      const payload = {
        hasta_id,
        hekim_id: hasta?.hekim_id || "00000000-0000-0000-0000-000000000000",
        randevu_id: randevu_id || null,
        sablon_id: seciliSablon.id,
        tani_kodu_icd10: taniKodu,
        hekim_notu: hekimNotu,
        form_verisi: formVerisi,
      };

      let res;
      if (muayeneId) {
        res = await apiIstegi(`/api/muayeneler/${muayeneId}`, {
          method: "PUT",
          body: JSON.stringify({ tani_kodu_icd10: taniKodu, hekim_notu: hekimNotu, form_verisi: formVerisi }),
        });
      } else {
        res = await apiIstegi("/api/muayeneler/", {
          method: "POST",
          body: JSON.stringify(payload),
        });
        setMuayeneId(res.id);
      }
      alert("Muayene kaydı kaydedildi!");
    } catch (err: any) {
      alert(err.message || "Muayene kaydedilemedi.");
    }
  };

  const muayeneKilitle = async () => {
    if (!muayeneId) {
      alert("Lütfen önce muayeneyi kaydedin.");
      return;
    }

    if (!confirm("Muayeneyi kilitlemek istediğinize emin misiniz? Kilitlenen muayeneler tekrar düzenlenemez!")) return;

    try {
      await apiIstegi(`/api/muayeneler/${muayeneId}/kilitle`, {
        method: "POST",
      });
      setKilitli(true);
      alert("Muayene kilitlendi ve mühürlendi!");
    } catch (err: any) {
      alert(err.message || "Kilitleme başarısız.");
    }
  };

  const pdfIndir = async () => {
    if (!muayeneId) {
      alert("Lütfen önce muayeneyi kaydedin.");
      return;
    }
    const token = localStorage.getItem("token");
    window.open(`http://localhost:8001/api/muayeneler/${muayeneId}/pdf?token=${token}`, "_blank");
  };

  if (yukleniyor) return <div className="p-8 text-center text-gray-500">Yükleniyor...</div>;

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      <div className="flex items-center justify-between">
        <Link href="/doktor/dashboard" className="flex items-center gap-1 text-sm font-semibold text-gray-500 hover:text-gray-900">
          <ArrowLeft className="h-4 w-4" />
          Dashboard'a Dön
        </Link>
        {kilitli && (
          <span className="flex items-center gap-1 px-3 py-1 bg-red-100 text-red-700 text-xs font-bold rounded-full">
            <Lock className="h-3.5 w-3.5" />
            MUAYENE KİLİTLİ (OKUMA MODU)
          </span>
        )}
      </div>

      {/* Hasta Özeti Header */}
      <div className="bg-white p-6 rounded-xl shadow-sm border border-purple-100 flex items-center justify-between">
        <div>
          <span className="text-xs font-bold text-purple-600 uppercase">Aktif Muayene</span>
          <h1 className="text-2xl font-bold text-gray-900">
            {hasta ? `${hasta.ad} ${hasta.soyad}` : "Hasta"}
          </h1>
          <p className="text-sm text-gray-500 font-mono">TC / Pasaport: {hasta?.kimlik_no || "-"}</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={muayeneKilitle}
            disabled={kilitli}
            className="flex items-center gap-2 bg-amber-600 hover:bg-amber-700 disabled:opacity-50 text-white font-bold text-sm px-4 py-2 rounded-lg transition-colors"
          >
            <Lock className="h-4 w-4" />
            Protokolü Kilitle
          </button>
          <button
            onClick={pdfIndir}
            className="flex items-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm px-4 py-2 rounded-lg transition-colors"
          >
            <FileDown className="h-4 w-4" />
            PDF Epikriz İndir
          </button>
        </div>
      </div>

      {/* Şablon Seçici */}
      <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 space-y-4">
        <label className="block text-sm font-bold text-gray-700">Anamnez Muayene Şablonu Seçin</label>
        <select
          disabled={kilitli}
          value={seciliSablon?.id || ""}
          onChange={(e) => {
            const s = sablonlar.find((x) => x.id === e.target.value);
            setSeciliSablon(s);
          }}
          className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-purple-600 bg-gray-50"
        >
          {sablonlar.map((s) => (
            <option key={s.id} value={s.id}>
              {s.sablon_adi} ({s.brans})
            </option>
          ))}
        </select>
      </div>

      {/* Dinamik Form Motoru */}
      {seciliSablon && (
        <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 space-y-6">
          <h2 className="text-lg font-bold text-gray-900 border-b pb-3 flex items-center gap-2">
            <Stethoscope className="h-5 w-5 text-purple-600" />
            Dinamik Anamnez Formu ({seciliSablon.sablon_adi})
          </h2>

          <div className="space-y-4">
            {(seciliSablon.sablon_semasi?.alanlar || []).map((alan: any) => (
              <div key={alan.alan_adi} className="space-y-1">
                <label className="block text-xs font-bold text-gray-700">
                  {alan.etiket} {alan.zorunlu && <span className="text-red-500">*</span>}
                </label>

                {alan.tip === "text" && (
                  <input
                    type="text"
                    disabled={kilitli}
                    value={formVerisi[alan.alan_adi] || ""}
                    onChange={(e) => handleFormChange(alan.alan_adi, e.target.value)}
                    className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-purple-600 disabled:bg-gray-100"
                  />
                )}

                {alan.tip === "textarea" && (
                  <textarea
                    rows={3}
                    disabled={kilitli}
                    value={formVerisi[alan.alan_adi] || ""}
                    onChange={(e) => handleFormChange(alan.alan_adi, e.target.value)}
                    className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-purple-600 disabled:bg-gray-100"
                  />
                )}

                {alan.tip === "number" && (
                  <input
                    type="number"
                    disabled={kilitli}
                    value={formVerisi[alan.alan_adi] || ""}
                    onChange={(e) => handleFormChange(alan.alan_adi, e.target.value)}
                    className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-purple-600 disabled:bg-gray-100"
                  />
                )}

                {alan.tip === "select" && (
                  <select
                    disabled={kilitli}
                    value={formVerisi[alan.alan_adi] || ""}
                    onChange={(e) => handleFormChange(alan.alan_adi, e.target.value)}
                    className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-purple-600 disabled:bg-gray-100"
                  >
                    <option value="">Seçiniz...</option>
                    {(alan.secenekler || []).map((sec: string) => (
                      <option key={sec} value={sec}>
                        {sec}
                      </option>
                    ))}
                  </select>
                )}

                {alan.tip === "checkbox" && (
                  <div className="flex items-center gap-2 pt-1">
                    <input
                      type="checkbox"
                      disabled={kilitli}
                      checked={!!formVerisi[alan.alan_adi]}
                      onChange={(e) => handleFormChange(alan.alan_adi, e.target.checked)}
                      className="h-4 w-4 text-purple-600 rounded"
                    />
                    <span className="text-xs text-gray-600 font-medium">Evet</span>
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* ICD-10 & Hekim Notu */}
          <div className="pt-4 border-t space-y-4">
            <div>
              <label className="block text-xs font-bold text-gray-700 mb-1">ICD-10 Tanı Kodu / Seçimi</label>
              <input
                type="text"
                disabled={kilitli}
                value={taniKodu}
                onChange={(e) => setTaniKodu(e.target.value)}
                className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-purple-600 font-semibold disabled:bg-gray-100"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-gray-700 mb-1">Hekim Serbest Notu</label>
              <textarea
                rows={3}
                disabled={kilitli}
                placeholder="Genel kanı, tedavi planı..."
                value={hekimNotu}
                onChange={(e) => setHekimNotu(e.target.value)}
                className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-purple-600 disabled:bg-gray-100"
              />
            </div>
          </div>

          <button
            onClick={muayeneKaydet}
            disabled={kilitli}
            className="w-full py-3 bg-purple-600 text-white font-bold rounded-lg hover:bg-purple-700 disabled:opacity-50"
          >
            Muayeneyi Kaydet
          </button>
        </div>
      )}
    </div>
  );
}
