"use client";

import React, { useMemo } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import { SablonSemasi, FormAlani } from "@/types/form-tipleri";
import { cn } from "@/lib/utils";

// --- Minimal UI Bileşenleri (shadcn esintili) ---
const Label = ({ className, children, ...props }: React.LabelHTMLAttributes<HTMLLabelElement>) => (
  <label className={cn("text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70", className)} {...props}>
    {children}
  </label>
);

const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(({ className, type, ...props }, ref) => {
  return (
    <input
      type={type}
      className={cn(
        "flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 transition-colors",
        className
      )}
      ref={ref}
      {...props}
    />
  )
});
Input.displayName = "Input";

const Textarea = React.forwardRef<HTMLTextAreaElement, React.TextareaHTMLAttributes<HTMLTextAreaElement>>(({ className, ...props }, ref) => {
  return (
    <textarea
      className={cn(
        "flex min-h-[80px] w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 transition-colors",
        className
      )}
      ref={ref}
      {...props}
    />
  )
});
Textarea.displayName = "Textarea";

const Select = React.forwardRef<HTMLSelectElement, React.SelectHTMLAttributes<HTMLSelectElement>>(({ className, children, ...props }, ref) => {
  return (
    <select
      className={cn(
        "flex h-10 w-full items-center justify-between rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 transition-colors appearance-none",
        className
      )}
      ref={ref}
      {...props}
    >
      {children}
    </select>
  )
});
Select.displayName = "Select";

const Button = React.forwardRef<HTMLButtonElement, React.ButtonHTMLAttributes<HTMLButtonElement>>(({ className, ...props }, ref) => {
  return (
    <button
      ref={ref}
      className={cn(
        "inline-flex items-center justify-center whitespace-nowrap rounded-md text-sm font-medium ring-offset-background transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 bg-primary text-primary-foreground hover:bg-primary/90 h-10 px-4 py-2",
        className
      )}
      {...props}
    />
  )
});
Button.displayName = "Button";

// --- Zod Şeması Üretici ---
const zodSemasiUret = (sablon: SablonSemasi) => {
  const semaObjesi: Record<string, z.ZodTypeAny> = {};

  sablon.alanlar.forEach((alan) => {
    let alanSemasi: z.ZodTypeAny;

    switch (alan.tip) {
      case "text":
      case "textarea":
      case "radio":
      case "select":
      case "date":
        alanSemasi = z.string();
        if (alan.zorunlu) {
          alanSemasi = (alanSemasi as z.ZodString).min(1, { message: "Bu alan zorunludur" });
        } else {
          alanSemasi = alanSemasi.optional().or(z.literal(""));
        }
        break;
      case "number":
      case "slider":
        alanSemasi = z.coerce.number();
        if (alan.min !== undefined) alanSemasi = (alanSemasi as z.ZodNumber).min(alan.min, { message: `Minimum değer: ${alan.min}` });
        if (alan.max !== undefined) alanSemasi = (alanSemasi as z.ZodNumber).max(alan.max, { message: `Maksimum değer: ${alan.max}` });
        if (!alan.zorunlu) alanSemasi = alanSemasi.optional();
        break;
      case "checkbox":
        alanSemasi = z.boolean();
        if (alan.zorunlu) alanSemasi = alanSemasi.refine(val => val === true, { message: "İşaretlenmesi zorunludur" });
        break;
      default:
        alanSemasi = z.any();
    }
    semaObjesi[alan.alan_adi] = alanSemasi;
  });

  return z.object(semaObjesi);
};

// --- Ana Bileşen ---
interface Props {
  sablonSemasi: SablonSemasi;
  onSubmit: (veri: any) => void;
  varsayilanDegerler?: Record<string, any>;
  kaydediyorMu?: boolean;
}

export default function DinamikAnamnezFormu({ sablonSemasi, onSubmit, varsayilanDegerler, kaydediyorMu = false }: Props) {
  // Dinamik form şemasını oluştur
  const dinamikSema = useMemo(() => zodSemasiUret(sablonSemasi), [sablonSemasi]);
  
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm({
    resolver: zodResolver(dinamikSema),
    defaultValues: varsayilanDegerler || {},
  });

  const alanRenderEt = (alan: FormAlani) => {
    const hata = errors[alan.alan_adi]?.message as string;
    
    return (
      <div key={alan.alan_adi} className="space-y-2 mb-6 animate-in fade-in slide-in-from-bottom-2 duration-500">
        <div className="flex items-center justify-between">
          <Label htmlFor={alan.alan_adi} className={cn(hata && "text-destructive")}>
            {alan.etiket} {alan.zorunlu && <span className="text-destructive">*</span>}
          </Label>
        </div>
        
        {alan.aciklama && (
          <p className="text-sm text-muted-foreground">{alan.aciklama}</p>
        )}

        <div className="mt-2">
          {alan.tip === "text" && (
            <Input id={alan.alan_adi} type="text" {...register(alan.alan_adi)} className={hata ? "border-destructive" : ""} />
          )}

          {alan.tip === "number" && (
            <Input id={alan.alan_adi} type="number" min={alan.min} max={alan.max} {...register(alan.alan_adi)} className={hata ? "border-destructive" : ""} />
          )}

          {alan.tip === "date" && (
            <Input id={alan.alan_adi} type="date" {...register(alan.alan_adi)} className={hata ? "border-destructive" : ""} />
          )}

          {alan.tip === "textarea" && (
            <Textarea id={alan.alan_adi} {...register(alan.alan_adi)} className={hata ? "border-destructive" : ""} />
          )}

          {alan.tip === "select" && (
            <div className="relative">
              <Select id={alan.alan_adi} {...register(alan.alan_adi)} className={hata ? "border-destructive" : ""}>
                <option value="">Seçiniz...</option>
                {alan.secenekler?.map((sec, i) => (
                  <option key={i} value={sec}>{sec}</option>
                ))}
              </Select>
            </div>
          )}

          {alan.tip === "radio" && (
            <div className="flex flex-col space-y-2 mt-2">
              {alan.secenekler?.map((sec, i) => (
                <div key={i} className="flex items-center space-x-2">
                  <input
                    type="radio"
                    id={`${alan.alan_adi}-${i}`}
                    value={sec}
                    {...register(alan.alan_adi)}
                    className="h-4 w-4 text-primary focus:ring-primary border-gray-300"
                  />
                  <Label htmlFor={`${alan.alan_adi}-${i}`} className="font-normal cursor-pointer">{sec}</Label>
                </div>
              ))}
            </div>
          )}
          
          {alan.tip === "checkbox" && (
            <div className="flex items-center space-x-2 mt-2">
              <input
                type="checkbox"
                id={alan.alan_adi}
                {...register(alan.alan_adi)}
                className="h-4 w-4 rounded border-gray-300 text-primary focus:ring-primary"
              />
              <Label htmlFor={alan.alan_adi} className="font-normal cursor-pointer">Onaylıyorum</Label>
            </div>
          )}
        </div>

        {hata && (
          <p className="text-sm font-medium text-destructive mt-1">{hata}</p>
        )}
      </div>
    );
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      <div className="grid gap-6">
        {sablonSemasi.alanlar.map((alan) => alanRenderEt(alan))}
      </div>
      
      <div className="pt-4 flex justify-end">
        <Button type="submit" disabled={kaydediyorMu}>
          {kaydediyorMu ? "Kaydediliyor..." : "Formu Kaydet"}
        </Button>
      </div>
    </form>
  );
}
