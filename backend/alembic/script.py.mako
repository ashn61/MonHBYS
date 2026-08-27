"""${message}

Revizyon ID: ${up_revision}
Revize Edilen: ${down_revision | comma,n}
Oluşturma Tarihi: ${create_date}

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

# revizyon tanımlayıcıları, Alembic tarafından kullanılır.
revision: str = ${repr(up_revision)}
down_revision: Union[str, None] = ${repr(down_revision)}
branch_labels: Union[str, Sequence[str], None] = ${repr(branch_labels)}
depends_on: Union[str, Sequence[str], None] = ${repr(depends_on)}


def yukselti() -> None:
    """Veritabanı şemasını yükselt (upgrade)."""
    ${upgrades if upgrades else "pass"}


def geri_al() -> None:
    """Veritabanı şemasını geri al (downgrade)."""
    ${downgrades if downgrades else "pass"}
