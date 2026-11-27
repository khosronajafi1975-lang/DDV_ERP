from sqlalchemy import func, select
from sqlalchemy.orm import Session
from src.infrastructure.database.engine import get_engine
from src.masterdata.logistics.equipment import EquipmentType

with Session(get_engine()) as session:
    total = session.scalar(select(func.count()).select_from(EquipmentType))
    active = session.scalar(
        select(func.count()).select_from(EquipmentType).where(EquipmentType.is_active.is_(True))
    )
print('TOTAL', total)
print('ACTIVE', active)
