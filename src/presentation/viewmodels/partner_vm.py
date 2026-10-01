# -*- coding: utf-8 -*-
from PySide6.QtCore import QObject, Signal
from src.domains.partner.repository import PartnerRepository

class PartnerViewModel(QObject):
    data_loaded = Signal(list)
    partner_added = Signal(bool, str)

    def __init__(self, repository: PartnerRepository):
        super().__init__()
        self.repo = repository

    def load_partners(self):
        try:
            partners = self.repo.get_all()
            self.data_loaded.emit(partners)
        except Exception as e:
            self.data_loaded.emit([])

    def add_partner(self, data: dict):
        try:
            limit_val = float(str(data.get("credit_limit", 0)).replace(",", ""))
            data["credit_limit"] = limit_val
            self.repo.add(data)
            self.load_partners()
            self.partner_added.emit(True, "پرونده طرف حساب با موفقیت ثبت شد.")
        except Exception as e:
            self.partner_added.emit(False, f"خطا در ثبت اطلاعات: {str(e)}")