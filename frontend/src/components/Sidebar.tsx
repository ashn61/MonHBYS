"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { useAuth } from "@/contexts/AuthContext";
import { 
  Users, 
  CalendarDays, 
  LayoutDashboard, 
  Settings, 
  LogOut,
  FileText
} from "lucide-react";

export function Sidebar() {
  const pathname = usePathname();
  const { kullanici, cikisYap } = useAuth();

  const isSuperAdmin = kullanici?.rol === "super_admin";
  const isKlinikAdmin = kullanici?.rol === "klinik_admin";
  const isDoktor = kullanici?.rol === "doktor";
  const isSekreter = kullanici?.rol === "sekreter";
  
  // Role göre menü öğeleri
  const sekreterMenu = [
    { name: "Hastalar", href: "/dashboard/hastalar", icon: Users },
    { name: "Randevular", href: "/dashboard/randevular", icon: CalendarDays },
  ];

  const doktorMenu = [
    { name: "Odalarım & Muayene", href: "/dashboard/muayene", icon: LayoutDashboard },
    { name: "Hastalarım", href: "/dashboard/hastalar", icon: Users },
    { name: "Şablonlar", href: "/dashboard/sablonlar", icon: FileText },
  ];

  const klinikAdminMenu = [
    { name: "Özet", href: "/dashboard", icon: LayoutDashboard },
    { name: "Personel Yönetimi", href: "/dashboard/kullanicilar", icon: Users },
    { name: "Odalar (Poliklinik)", href: "/dashboard/odalar", icon: Settings },
    { name: "Anamnez Şablonları", href: "/dashboard/sablonlar", icon: FileText },
  ];
  
  const superAdminMenu = [
    { name: "Hastane / Klinikler", href: "/dashboard/klinikler", icon: Settings },
  ];

  let menu: any[] = [];
  if (isSuperAdmin) menu = superAdminMenu;
  else if (isKlinikAdmin) menu = klinikAdminMenu;
  else if (isDoktor) menu = doktorMenu;
  else if (isSekreter) menu = sekreterMenu;

  return (
    <div className="flex h-screen w-64 flex-col border-r bg-card px-3 py-4 shadow-sm hidden md:flex">
      <div className="mb-8 px-4">
        <h2 className="text-2xl font-bold tracking-tight text-primary">KlinikBulut</h2>
        <p className="text-xs text-muted-foreground mt-1 capitalize">{kullanici?.rol} Paneli</p>
      </div>

      <nav className="flex-1 space-y-1">
        {menu.map((item) => {
          const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                active 
                  ? "bg-primary/10 text-primary" 
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              <item.icon className="h-4 w-4" />
              {item.name}
            </Link>
          );
        })}
      </nav>

      <div className="mt-auto pt-4 border-t space-y-1">
        <Link
          href="/dashboard/ayarlar"
          className="flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium text-muted-foreground hover:bg-muted transition-colors"
        >
          <Settings className="h-4 w-4" />
          Ayarlar
        </Link>
        <button
          onClick={cikisYap}
          className="flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm font-medium text-destructive hover:bg-destructive/10 transition-colors"
        >
          <LogOut className="h-4 w-4" />
          Çıkış Yap
        </button>
      </div>
    </div>
  );
}
