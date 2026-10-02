import unittest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.infrastructure.database.base import Base
from src.domains.shipment.models import InquiryCase, InquiryCargoDimension, InquiryQuoteLine, InquiryAttachment
from src.domains.shipment.repository import ShipmentRepository
from src.domains.shipment.inquiry_service import InquiryService

class InquiryIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine("sqlite:///:memory:")
        Base.metadata.create_all(cls.engine)
        cls.factory = sessionmaker(cls.engine, expire_on_commit=False)

    def setUp(self):
        with self.factory() as session:
            for table in reversed(Base.metadata.sorted_tables):
                session.execute(table.delete())
            session.commit()
        self.repo = ShipmentRepository(self.factory)
        self.service = InquiryService(self.repo)

    def test_create_query_relationships_and_crud(self):
        case = self.service.create_inquiry({
            "customer_name": "Acme",
            "transport_mode": "air",
            "gross_weight": 40,
            "dimensions": [{"length_cm": 100, "width_cm": 50, "height_cm": 40, "qty": 2}],
            "quote_lines": [{"charge_key": "freight", "charge_name_fa": "کرایه", "amount": 125}]
        })
        self.assertEqual(case.inquiry_no, "INQ-2026-000001")
        self.assertEqual(case.cbm_total, 0.4)
        self.assertEqual(case.volumetric_weight, 66.667)
        self.assertEqual(case.chargeable_weight, 66.667)
        self.assertEqual(case.quote_total, 125)

        loaded = self.repo.get(case.id)
        self.assertEqual(len(loaded.dimensions), 1)
        self.assertEqual(len(loaded.quote_lines), 1)
        self.assertEqual(len(self.repo.list(filters={"customer_name": "Acme"})), 1)
        self.assertEqual(self.repo.count(), 1)

        self.repo.update(case.id, {"status": "quoted"})
        self.assertEqual(self.repo.get(case.id).status, "quoted")
        self.assertTrue(self.repo.delete(case.id))
        self.assertEqual(self.repo.count(), 0)

    def test_all_model_types_persist(self):
        with self.repo.transaction() as s:
            c = InquiryCase(inquiry_no="INQ-X-000001", customer_name="Persist", dimensions=[], quote_lines=[], attachments=[])
            s.add(c)
            s.flush()
            s.add_all([
                InquiryCargoDimension(case_id=c.id, length_cm=10, width_cm=20, height_cm=30, qty=1),
                InquiryQuoteLine(case_id=c.id, charge_key="x", charge_name_fa="هزینه", amount=4),
                InquiryAttachment(case_id=c.id, file_name="a.pdf", file_size=10)
            ])
        with self.factory() as s:
            self.assertEqual(s.query(InquiryCase).count(), 1)
            self.assertEqual(s.query(InquiryCargoDimension).count(), 1)
            self.assertEqual(s.query(InquiryQuoteLine).count(), 1)
            self.assertEqual(s.query(InquiryAttachment).count(), 1)

if __name__ == "__main__":
    unittest.main()
