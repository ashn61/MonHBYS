"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { apiIstegi } from "@/lib/api-client";
import { Building, User, Lock, Mail, Activity } from "lucide-react";

export default function LoginSayfasi() {
  const [tab, setTab] = useState<"personel" | "master">("personel");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [hata, setHata] = useState("");
  const [yukleniyor, setYukleniyor] = useState(false);
  const router = useRouter();
  const { girisYap } = useAuth();

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setHata("");
    setYukleniyor(true);

    try {
      const formVerisi = new URLSearchParams();
      formVerisi.append("username", username);
      formVerisi.append("password", password);

      const yanit = await apiIstegi("/api/auth/giris", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: formVerisi.toString(),
      });

      if (yanit.erisim_tokeni) {
        girisYap(yanit.erisim_tokeni);
      } else {
        setHata("Bilinmeyen bir hata oluştu.");
      }
    } catch (err: any) {
      setHata(err.message || "Giriş yapılamadı. Bilgilerinizi kontrol edin.");
    } finally {
      setYukleniyor(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-gray-50 text-gray-900 font-sans px-4">
      <div className="w-full max-w-md bg-white rounded-2xl shadow-xl overflow-hidden">
        
        {/* Header */}
        <div className="bg-blue-600 px-6 py-8 text-white text-center">
          <div className="flex justify-center mb-4">
            <div className="bg-white/20 p-3 rounded-full">
              <Activity className="h-10 w-10 text-white" />
            </div>
          </div>
          <h1 className="text-3xl font-bold tracking-tight">KlinikBulut</h1>
          <p className="text-blue-100 mt-2 text-sm">Akıllı Klinik Yönetim Sistemi</p>
        </div>

        <div className="p-8">
          {/* Tabs */}
          <div className="flex rounded-lg bg-gray-100 p-1 mb-8">
            <button
              onClick={() => { setTab("personel"); setUsername(""); setPassword(""); setHata(""); }}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-all ${
                tab === "personel" 
                  ? "bg-white text-blue-600 shadow-sm" 
                  : "text-gray-500 hover:text-gray-700"
              }`}
            >
              Personel Girişi
            </button>
            <button
              onClick={() => { setTab("master"); setUsername(""); setPassword(""); setHata(""); }}
              className={`flex-1 py-2 px-4 rounded-md text-sm font-medium transition-all ${
                tab === "master" 
                  ? "bg-white text-blue-600 shadow-sm" 
                  : "text-gray-500 hover:text-gray-700"
              }`}
            >
              Kurum Girişi
            </button>
          </div>

          {/* Error Message */}
          {hata && (
            <div className="mb-6 p-4 rounded-md bg-red-50 border border-red-200">
              <p className="text-sm text-red-600 text-center font-medium">{hata}</p>
            </div>
          )}

          {/* Form */}
          <form onSubmit={handleLogin} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {tab === "personel" ? "E-posta Adresi" : "Hastane / Klinik Kodu"}
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  {tab === "personel" ? (
                    <Mail className="h-5 w-5 text-gray-400" />
                  ) : (
                    <Building className="h-5 w-5 text-gray-400" />
                  )}
                </div>
                <input
                  type={tab === "personel" ? "email" : "text"}
                  required
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  className="block w-full pl-10 pr-3 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-600 focus:border-transparent outline-none transition-all"
                  placeholder={tab === "personel" ? "ornek@klinik.com" : "Örn: FARABI_01"}
                />
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Şifre</label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                  <Lock className="h-5 w-5 text-gray-400" />
                </div>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="block w-full pl-10 pr-3 py-2.5 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-600 focus:border-transparent outline-none transition-all"
                  placeholder="••••••••"
                />
              </div>
            </div>

            <button
              type="submit"
              disabled={yukleniyor}
              className="w-full flex justify-center py-3 px-4 border border-transparent rounded-lg shadow-sm text-sm font-bold text-white bg-blue-600 hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-600 transition-colors disabled:opacity-70 disabled:cursor-not-allowed mt-4"
            >
              {yukleniyor ? "Giriş Yapılıyor..." : "Giriş Yap"}
            </button>
          </form>

          <div className="mt-8 text-center text-sm text-gray-500">
            {tab === "personel" ? (
              <p>Personel hesabınız yoksa kurum yöneticinizle iletişime geçin.</p>
            ) : (
              <p>Yeni klinik kaydı için süper admin ile görüşün.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
