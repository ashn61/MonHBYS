"use client";

import React, { createContext, useContext, useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { apiIstegi } from "@/lib/api-client";

// Basit JWT decode (sadece payload)
function parseJwt(token: string) {
  try {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(window.atob(base64).split('').map(function(c) {
        return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
    }).join(''));

    return JSON.parse(jsonPayload);
  } catch (e) {
    return null;
  }
}

export interface KullaniciVerisi {
  id: string;
  klinik_id: string;
  rol: "super_admin" | "klinik_admin" | "doktor" | "sekreter";
  eposta: string;
}

interface AuthContextType {
  kullanici: KullaniciVerisi | null;
  yukleniyor: boolean;
  girisYap: (token: string) => void;
  cikisYap: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [kullanici, setKullanici] = useState<KullaniciVerisi | null>(null);
  const [yukleniyor, setYukleniyor] = useState(true);
  const router = useRouter();

  useEffect(() => {
    // Sayfa yüklendiğinde token kontrolü
    const token = localStorage.getItem("token");
    if (token) {
      const payload = parseJwt(token);
      if (payload && payload.exp * 1000 > Date.now()) {
        setKullanici({
          id: payload.sub,
          klinik_id: payload.klinik_id,
          rol: payload.rol,
          eposta: payload.eposta,
        });
      } else {
        // Token süresi geçmiş
        localStorage.removeItem("token");
      }
    }
    setYukleniyor(false);
  }, []);

  const girisYap = (token: string) => {
    localStorage.setItem("token", token);
    const payload = parseJwt(token);
    if (payload) {
      const rol = payload.rol;
      setKullanici({
        id: payload.sub,
        klinik_id: payload.klinik_id,
        rol: rol,
        eposta: payload.eposta,
      });
      // Role göre yönlendir
      if (rol === "super_admin") {
        router.push("/super-admin/dashboard");
      } else if (rol === "klinik_admin") {
        router.push("/klinik-admin/dashboard");
      } else if (rol === "doktor") {
        router.push("/doktor/dashboard");
      } else {
        router.push("/sekreter/randevular");
      }
    }
  };

  const cikisYap = () => {
    localStorage.removeItem("token");
    setKullanici(null);
    router.push("/login");
  };

  return (
    <AuthContext.Provider value={{ kullanici, yukleniyor, girisYap, cikisYap }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth hook'u bir AuthProvider içinde kullanılmalıdır.");
  }
  return context;
}
