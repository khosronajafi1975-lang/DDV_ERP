# -*- coding: utf-8 -*-
from typing import List, Optional
from src.core.database import db_manager
from src.domains.partner.models import Partner

class PartnerRepository:
    def __init__(self, db_mgr=None):
        self.db = db_mgr or db_manager
        Partner.metadata.create_all(bind=self.db.engine)

    def get_all(self) -> List[Partner]:
        with self.db.get_session() as session:
            return session.query(Partner).order_by(Partner.id.desc()).all()

    def add(self, partner_data: dict) -> Partner:
        with self.db.get_session() as session:
            partner = Partner(**partner_data)
            session.add(partner)
            session.commit()
            session.refresh(partner)
            return partner