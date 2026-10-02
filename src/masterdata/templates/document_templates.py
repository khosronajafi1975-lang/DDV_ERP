from sqlalchemy import String, Integer, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from src.infrastructure.database.base import Base
from pydantic import BaseModel, ConfigDict

class DocumentTemplate(Base):
    __tablename__ = "md_document_templates"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    content_html: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[str] = mapped_column(String(10), default="1.0")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class TemplateSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    code: str
    name: str
    content_html: str
    version: str = "1.0"
