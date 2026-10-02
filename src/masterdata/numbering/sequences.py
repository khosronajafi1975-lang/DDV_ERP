from sqlalchemy import String, Integer, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from src.infrastructure.database.base import Base
from pydantic import BaseModel, Field, ConfigDict

class DocumentSequence(Base):
    __tablename__ = "md_document_sequences"
    __table_args__ = {"schema": "masterdata", "extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    document_type: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    prefix: Mapped[str] = mapped_column(String(10), nullable=False)
    suffix: Mapped[str] = mapped_column(String(10), default="")
    padding: Mapped[int] = mapped_column(Integer, default=6)
    current_value: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

class SequenceSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_type: str
    prefix: str
    padding: int = 6
    current_value: int = 0
