import unittest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.infrastructure.database.base import Base
from src.domains.shipment.repository import ShipmentRepository
from src.domains.shipment.inquiry_service import InquiryService, InquiryValidationError
class InquiryServiceTests(unittest.TestCase):
 def setUp(self):
  self.e=create_engine("sqlite:///:memory:"); Base.metadata.create_all(self.e); self.svc=InquiryService(ShipmentRepository(sessionmaker(self.e,expire_on_commit=False)))
 def test_math(self):
  self.assertEqual(self.svc.calculate_cbm(100,50,40,2),Decimal("0.400000")); self.assertEqual(self.svc.calculate_volumetric_weight([{"length_cm":100,"width_cm":50,"height_cm":40,"qty":2}]),Decimal("66.667")); self.assertEqual(self.svc.chargeable_weight(70,60),70)
 def test_validation(self):
  with self.assertRaises(InquiryValidationError): self.svc.create_inquiry({"customer_name":""})
  with self.assertRaises(InquiryValidationError): self.svc.calculate_volumetric_weight([],"road")
if __name__=="__main__": unittest.main()
