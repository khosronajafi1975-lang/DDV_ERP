# src/app/container.py
from src.infrastructure.database.session import session_scope
from src.infrastructure.repositories.crm_repository import SqlCustomerRepository
# فرض بر اینکه سرویس شما اینجا تعریف شده است
from src.domains.crm.services.customer_service import CustomerService 

class Container:
    """Composition Root برای مدیریت چرخه حیات سرویس‌ها."""
    
    @staticmethod
    def get_customer_service():
        # در اینجا می‌توانید از یک Session واقعی استفاده کنید
        # برای شروع، متد کارخانه‌ای به این شکل خواهد بود:
        repo = SqlCustomerRepository(None) # نیاز به اصلاح ساختار برای دریافت session دارد
        return CustomerService(repo)

# استفاده در بخش‌های دیگر برنامه:
# service = Container.get_customer_service()
