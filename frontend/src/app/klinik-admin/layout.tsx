"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuth } from "@/contexts/AuthContext";
import { Building, LayoutDashboard, Users, DoorClosed, FileSpreadsheet, ShieldCheck, LogOut } from "lucide-react";

export default function KlinikAdminLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { kullanici, cikisYap } = useAuth();

  const menu = [
    { text: "Dashboard", href: "/klinik-admin/dashboard", icon: LayoutDashboard },
    { text: "Personel Yönetimi", href: "/klinik-admin/personel", icon: Users },
    { text: "Oda & Poliklinikler", href: "/klinik-admin/odalar", icon: DoorClosed },
    { text: "Anamnez Şablonları", href: "/klinik-admin/anamnez-sablonlari", icon: FileSpreadsheet },
    { text: "KVKK İşlem Kayıtları", href: "/klinik-admin/islem-kayitlari", icon: ShieldCheck },
  ];

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col md:flex-row">
      {/* Sidebar */}
      <aside className="w-full md:w-64 bg-slate-900 text-white flex flex-col justify-between p-4">
        <div>
          <div className="flex items-center gap-3 px-2 py-4 border-b border-slate-800 mb-6">
            <div className="bg-blue-600 p-2 rounded-lg text-white">
              <Building className="h-6 w-6" />
            </div>
            <div>
              <h1 className="font-bold text-base leading-tight truncate">Hastane Paneli</h1>
              <p className="text-xs text-blue-400 font-mono">Klinik Admin</p>
            </div>
          </div>

          <nav className="space-y-1">
            {menu.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                    active ? "bg-blue-600 text-white" : "text-slate-300 hover:bg-slate-800 hover:text-white"
                  }`}
                >
                  <Icon className="h-5 w-5" />
                  {item.text}
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="pt-4 border-t border-slate-800">
          <div className="px-2 mb-3">
            <p className="text-xs font-semibold text-slate-400">Giriş Hesabı:</p>
            <p className="text-sm font-medium text-slate-200 truncate">{kullanici?.eposta || "Klinik Admin"}</p>
          </div>
          <button
            onClick={cikisYap}
            className="w-full flex items-center gap-2 px-3 py-2 text-sm font-medium text-red-400 hover:bg-slate-800 hover:text-red-300 rounded-lg transition-colors"
          >
            <LogOut className="h-4 w-4" />
            Çıkış Yap
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-6 md:p-8 overflow-y-auto">
        {children}
      </main>
    </div>
  );
}
