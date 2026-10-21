# -*- coding: utf-8 -*-
from .service import ShipmentService

class ShipmentViewModel:
    def __init__(self, service: ShipmentService = None):
        self.service = service or ShipmentService()

    def find_customer(self, code: str):
        return self.service.get_customer_by_code(code)

    def calculate_row_metrics(self, length: float, width: float, height: float, count: int):
        return self.service.calculate_cbm(length, width, height, count)

    def submit_record(self, payload: dict):
        try:
            res = self.service.save_shipment(payload)
            return True, res["message"]
        except Exception as e:
            return False, str(e)
