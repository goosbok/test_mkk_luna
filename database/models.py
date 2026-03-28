from uuid import uuid4
from datetime import datetime, timezone

from sqlalchemy import Column, Enum, Integer, String, Index
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSON
import enum

from database.db import Base


class BaseModel(Base):
    __abstract__ = True

    id = Column(PG_UUID(as_uuid=True), primary_key=True, index=True, default=uuid4)
    created_at = Column(String, nullable=False, default=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class Currency(str, enum.Enum):
    RUB = "RUB"
    USD = "USD"
    EUR = "EUR"
    

class Payment(BaseModel):
    __tablename__ = "payments"

    amount = Column(Integer, nullable=False)
    currency = Column(Enum(Currency), nullable=False)
    status = Column(Enum(PaymentStatus), nullable=False)
    processed_at = Column(String, nullable=True)
    description = Column(String, nullable=True)
    additional_info = Column(JSON, nullable=True)
    idempotency_key = Column(String, nullable=False, unique=True)
    webhook_url = Column(String, nullable=True)

    __table_args__ = (
        Index('idx_payments_idempotency_key', 'idempotency_key', unique=True),
    )


class Outbox(BaseModel):
    __tablename__ = "outbox"

    event_type = Column(String, nullable=False)
    payload = Column(String, nullable=False)
    processed_at = Column(String, nullable=True)