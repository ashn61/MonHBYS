from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class RandevuTemel(BaseModel):
    hasta_id: str
    hekim_id: str
    randevu_tarihi: datetime
    durum: str = "bekliyor"
    notlar: Optional[str] = None

class RandevuOlustur(RandevuTemel):
    pass

class RandevuGuncelle(BaseModel):
    durum: Optional[str] = None
    notlar: Optional[str] = None

class RandevuYanit(RandevuTemel):
    id: str
    klinik_id: str
    olusturma_tarihi: datetime

    model_config = ConfigDict(from_attributes=True)
