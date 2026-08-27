/**
 * KlinikBulut - Frontend Form Tipleri
 * Backend'deki Pydantic şemalarının TypeScript karşılıkları.
 */

export type AlanTipi = 
  | "text" 
  | "textarea" 
  | "number" 
  | "select" 
  | "multiselect" 
  | "checkbox" 
  | "radio" 
  | "date" 
  | "slider";

export interface FormAlani {
  alan_adi: string;
  etiket: string;
  tip: AlanTipi;
  zorunlu?: boolean;
  secenekler?: string[];
  varsayilan?: any;
  min?: number;
  max?: number;
  aciklama?: string;
}

export interface SablonSemasi {
  alanlar: FormAlani[];
}

export interface AnamnezSablonu {
  id: string;
  klinik_id?: string;
  brans: string;
  sablon_adi: string;
  sablon_semasi: SablonSemasi;
  versiyon: number;
  aktif_mi: boolean;
  olusturma_tarihi: string;
}
