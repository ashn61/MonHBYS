"use client";

import React, { useEffect, useState } from "react";
import { apiIstegi } from "@/lib/api-client";
import { Plus, Trash2, FileText } from "lucide-react";

export default function KlinikAdminAnamnezSablonlari() {
  const [sablonlar, setSablonlar] = useState<any[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [builderOpen, setBuilderOpen] = useState(false);
  const [brans, setBrans] = useState("");
  const [sablonAdi, setSablonAdi] = useState("");
  const [alanlar, setAlanlar] = useState<any[]>([]);

  const sablonlariGetir = async () => {
    try {
      const res = await apiIstegi("/api/anamnez-sablonlari/");
      setSablonlar(res || []);
    } catch (err) {
      console.error(err);
    } finally {
      setYukleniyor(false);
    }
  };

  useEffect(() => {
    sablonlariGetir();
  }, []);

  const alanEkle = (tip: string) => {
    const yeniAlan = {
      alan_adi: `field_${Date.now()}`,
      etiket: tip === "text" ? "Metin Alanı" : tip === "textarea" ? "Uzun Not" : tip === "number" ? "Sayısal Değer" : tip === "select" ? "Seçenek Kutusu" : "Onay Kutusu",
      tip: tip,
      zorunlu: false,
      secenekler: tip === "select" ? ["Seçenek 1", "Seçenek 2"] : [],
    };
    setAlanlar([...alanlar, yeniAlan]);
  };

  const alanSil = (index: number) => {
    setAlanlar(alanlar.filter((_, i) => i !== index));
  };

  const alanGuncelle = (index: number, key: string, val: any) => {
    const yeni = [...alanlar];
    yeni[index][key] = val;
    setAlanlar(yeni);
  };

  const handleKaydet = async () => {
    if (!sablonAdi || !brans || alanlar.length === 0) {
      alert("Lütfen şablon adını, branşı girin ve en az bir alan ekleyin.");
      return;
    }

    try {
      await apiIstegi("/api/anamnez-sablonlari/", {
        method: "POST",
        body: JSON.stringify({
          brans,
          sablon_adi: sablonAdi,
          sablon_semasi: { alanlar },
        }),
      });
      setBuilderOpen(false);
      setBrans("");
      setSablonAdi("");
      setAlanlar([]);
      sablonlariGetir();
    } catch (err: any) {
      alert(err.message || "Şablon kaydedilemedi.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Anamnez Şablon Tasarlayıcı (Form Builder)</h1>
          <p className="text-gray-500 text-sm">Muayene formlarında hekimlerin dolduracağı özel alanları tanımlayın</p>
        </div>
        <button
          onClick={() => setBuilderOpen(true)}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-700 text-white font-medium px-4 py-2.5 rounded-lg shadow-sm transition-colors text-sm"
        >
          <Plus className="h-4 w-4" />
          Yeni Şablon Tasarla
        </button>
      </div>

      {yukleniyor ? (
        <div className="p-8 text-center text-gray-500">Şablonlar yükleniyor...</div>
      ) : builderOpen ? (
        <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 space-y-6">
          <div className="flex justify-between items-center border-b pb-4">
            <h2 className="text-lg font-bold text-gray-900">Görsel Form Oluşturucu</h2>
            <button onClick={() => setBuilderOpen(false)} className="text-sm text-gray-500 hover:text-gray-700">İptal</button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">Şablon Adı</label>
              <input
                type="text"
                placeholder="Örn: Nöroloji Muayene Şablonu"
                value={sablonAdi}
                onChange={(e) => setSablonAdi(e.target.value)}
                className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-blue-600"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-gray-700 mb-1">Branş</label>
              <input
                type="text"
                placeholder="Örn: Nöroloji"
                value={brans}
                onChange={(e) => setBrans(e.target.value)}
                className="w-full border rounded-lg p-2.5 text-sm outline-none focus:ring-2 focus:ring-blue-600"
              />
            </div>
          </div>

          <div>
            <p className="text-xs font-semibold text-gray-700 mb-2">Form Alanı Ekle:</p>
            <div className="flex flex-wrap gap-2">
              <button onClick={() => alanEkle("text")} className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-800 text-xs font-medium rounded-md border">+ Metin Kutusu</button>
              <button onClick={() => alanEkle("textarea")} className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-800 text-xs font-medium rounded-md border">+ Uzun Not (Textarea)</button>
              <button onClick={() => alanEkle("number")} className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-800 text-xs font-medium rounded-md border">+ Sayısal (VAS Skala vb)</button>
              <button onClick={() => alanEkle("select")} className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-800 text-xs font-medium rounded-md border">+ Açılır Liste (Select)</button>
              <button onClick={() => alanEkle("checkbox")} className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 text-gray-800 text-xs font-medium rounded-md border">+ Onay Kutusu (Checkbox)</button>
            </div>
          </div>

          <div className="space-y-3 pt-4">
            <p className="text-sm font-bold text-gray-800">Eklenen Form Elemanları ({alanlar.length}):</p>
            {alanlar.map((alan, index) => (
              <div key={index} className="p-4 border rounded-lg bg-gray-50 flex items-center justify-between gap-4">
                <div className="flex-1 grid grid-cols-1 md:grid-cols-3 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-gray-500">Alan Etiketi (Başlık)</label>
                    <input
                      type="text"
                      value={alan.etiket}
                      onChange={(e) => alanGuncelle(index, "etiket", e.target.value)}
                      className="w-full border rounded p-1.5 text-sm bg-white"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-gray-500">Alan Kodu</label>
                    <input
                      type="text"
                      value={alan.alan_adi}
                      onChange={(e) => alanGuncelle(index, "alan_adi", e.target.value)}
                      className="w-full border rounded p-1.5 text-sm bg-white font-mono"
                    />
                  </div>
                  <div className="flex items-center gap-2 pt-4">
                    <label className="text-xs text-gray-700 font-semibold flex items-center gap-1 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={alan.zorunlu}
                        onChange={(e) => alanGuncelle(index, "zorunlu", e.target.checked)}
                      />
                      Zorunlu Alan
                    </label>
                  </div>
                </div>

                <button onClick={() => alanSil(index)} className="p-2 text-red-600 hover:bg-red-50 rounded-lg">
                  <Trash2 className="h-5 w-5" />
                </button>
              </div>
            ))}
          </div>

          <button onClick={handleKaydet} className="w-full py-3 bg-blue-600 text-white font-bold rounded-lg hover:bg-blue-700">
            Form Şablonunu Kaydet
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {sablonlar.map((s) => (
            <div key={s.id} className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 space-y-4">
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="font-bold text-lg text-gray-900 flex items-center gap-2">
                    <FileText className="h-5 w-5 text-blue-600" />
                    {s.sablon_adi}
                  </h3>
                  <span className="text-xs text-gray-500 font-medium">Branş: {s.brans}</span>
                </div>
                <span className="px-2.5 py-1 bg-blue-50 text-blue-700 text-xs font-semibold rounded-full">v{s.versiyon}</span>
              </div>

              <div className="border-t pt-3 space-y-1">
                <p className="text-xs font-semibold text-gray-700">Form Alanları:</p>
                <div className="flex flex-wrap gap-1">
                  {(s.sablon_semasi?.alanlar || []).map((a: any, idx: number) => (
                    <span key={idx} className="px-2 py-0.5 bg-gray-100 text-gray-700 text-xs rounded border">
                      {a.etiket} ({a.tip})
                    </span>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
