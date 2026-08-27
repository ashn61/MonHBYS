from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime

class IslemKaydiYanit(BaseModel):
    id: str
    klinik_id: str
    kullanici_id: Optional[str] = None
    hasta_id: Optional[str] = None
    islem_tipi: str
    detay: Optional[str] = None
    zaman: datetime

    model_config = ConfigDict(from_attributes=True)
