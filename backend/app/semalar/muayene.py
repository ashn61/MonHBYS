import uuid
from pydantic import BaseModel, ConfigDict
from typing import Optional, Dict, Any, Union
from datetime import datetime

class MuayeneTemel(BaseModel):
    hasta_id: Union[uuid.UUID, str]
    hekim_id: Union[uuid.UUID, str]
    randevu_id: Optional[Union[uuid.UUID, str]] = None
    oda_id: Optional[Union[uuid.UUID, str]] = None
    sablon_id: Union[uuid.UUID, str]
    tani_kodu_icd10: Optional[str] = None
    hekim_notu: Optional[str] = None
    form_verisi: Dict[str, Any] = {}
    kilitli_mi: bool = False

class MuayeneOlustur(MuayeneTemel):
    pass

class MuayeneYanit(MuayeneTemel):
    id: Union[uuid.UUID, str]
    klinik_id: Union[uuid.UUID, str]
    olusturma_tarihi: datetime

    model_config = ConfigDict(from_attributes=True)

class MuayeneGuncelle(BaseModel):
    hekim_notu: Optional[str] = None
    form_verisi: Optional[Dict[str, Any]] = None
