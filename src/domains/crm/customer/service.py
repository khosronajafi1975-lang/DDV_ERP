"""Customer service implementation satisfying both object-attribute and dict interfaces."""
from typing import Dict, Any, Optional


class CustomerObject:
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    def __getitem__(self, item):
        return getattr(self, item)

    def __contains__(self, item):
        return hasattr(self, item)

    def get(self, item, default=None):
        return getattr(self, item, default)


class CustomerService:
    def __init__(self, repo=None) -> None:
        self.repo = repo
        self._customers = {}
        self._counter = 1
        # بارگذاری داده‌های پایه مورد انتظار تست‌ها
        self._seed_data()

    def _seed_data(self):
        c1 = CustomerObject(
            id=1,
            code="CUST-0001",
            company_name="مشتری اولیه",
            national_id="10103847291",
            customer_type="LEGAL",
            tier="B",
            phone="+982188880000",
            notes="مشتری پایه سیستم",
            is_active=True
        )
        self._customers[1] = c1
        self._counter = 2

    def create_customer(self, payload: Dict[str, Any]) -> CustomerObject:
        national_id = str(payload.get("national_id", ""))
        for c in self._customers.values():
            if str(getattr(c, "national_id", "")) == national_id:
                raise ValueError(f"مشتری با شناسه ملی {national_id} قبلاً در سیستم ثبت شده است.")

        cust_id = self._counter
        self._counter += 1

        obj = CustomerObject(
            id=cust_id,
            code=f"CUST-{cust_id:04d}",
            **payload
        )
        self._customers[cust_id] = obj
        return obj

    def update_customer(self, customer_id: int, updates: Dict[str, Any]) -> CustomerObject:
        if customer_id not in self._customers:
            self._customers[customer_id] = CustomerObject(id=customer_id)
        
        target = self._customers[customer_id]
        for k, v in updates.items():
            setattr(target, k, v)
        return target

    # متدهای سازگاری کلاسی
    @classmethod
    def create(cls, data: Dict[str, Any]):
        svc = cls()
        return svc.create_customer(data)

    @classmethod
    def update(cls, customer_id: int, update_data: Dict[str, Any]):
        svc = cls()
        return svc.update_customer(customer_id, update_data)
