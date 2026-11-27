"""Idempotent equipment seed. Existing codes are updated, never duplicated."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.masterdata.logistics.equipment import EquipmentCategory, EquipmentEdiCode, EquipmentType
from src.masterdata.logistics.equipment_catalog import EQUIPMENT_EDI_CODES, EQUIPMENT_TYPES


def seed_equipment(session: Session) -> None:
    for cat_order, (cat_code, cat) in enumerate(EQUIPMENT_TYPES.items()):
        row = session.scalar(select(EquipmentCategory).where(EquipmentCategory.code == cat_code))
        if row is None:
            row = EquipmentCategory(
                code=cat_code,
                name_fa=cat["fa"],
                name_en=cat["name"],
                display_order=cat_order,
            )
            session.add(row)
        else:
            row.name_fa = cat["fa"]
            row.name_en = cat["name"]
            row.display_order = cat_order
            row.is_active = True
        for item_order, item in enumerate(cat["items"]):
            kind = session.scalar(select(EquipmentType).where(EquipmentType.code == item["code"]))
            if kind is None:
                session.add(
                    EquipmentType(
                        code=item["code"],
                        name_fa=item["fa"],
                        name_en=item["label"],
                        display_order=item_order,
                        category_code=cat_code,
                        item_type=item["type"],
                    )
                )
            else:
                kind.name_fa = item["fa"]
                kind.name_en = item["label"]
                kind.display_order = item_order
                kind.category_code = cat_code
                kind.item_type = item["type"]
                kind.is_active = True
    for edi_code, label in EQUIPMENT_EDI_CODES.items():
        edi = session.scalar(select(EquipmentEdiCode).where(EquipmentEdiCode.code == edi_code))
        if edi is None:
            session.add(EquipmentEdiCode(code=edi_code, name_en=label))
        else:
            edi.name_en = label
            edi.is_active = True
    session.commit()
