from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from database.models import PaymentStatus, Currency

class PaymentCreateRequest(BaseModel):
    """Запрос на создание платежа"""
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "amount": 1500.00,
                    "currency": "RUB",
                    "description": "Оплата заказа #12345",
                    "metadata": {
                        "order_id": "12345",
                        "customer_id": "67890",
                        "product": "Premium subscription"
                    },
                    "webhook_url": "https://example.com/webhooks/payment"
                },
                {
                    "amount": 99.99,
                    "currency": "USD",
                    "description": "Оплата подписки на месяц",
                    "metadata": {
                        "subscription_id": "sub_2024_03",
                        "user_email": "user@example.com",
                        "plan": "monthly"
                    },
                    "webhook_url": "https://myapp.com/api/payment-callback"
                },
                {
                    "amount": 250.50,
                    "currency": "EUR",
                    "description": "Пополнение баланса пользователя",
                    "metadata": {
                        "user_id": "user_123",
                        "balance_operation": "deposit",
                        "source": "payment_page"
                    },
                    "webhook_url": "https://service.io/webhooks/payments"
                }
            ]
        }
    }
    
    amount: float = Field(
        ...,
        description="Сумма платежа",
        gt=0,
        example=1000.50
    )
    currency: Currency = Field(
        ...,
        description="Валюта платежа (USD, EUR, RUB)",
        example="USD"
    )
    description: str = Field(
        ...,
        description="Описание платежа",
        min_length=1,
        max_length=500,
        example="Оплата заказа #12345"
    )
    metadata: dict = Field(
        ...,
        description="Дополнительные метаданные платежа",
        example={"order_id": "12345", "customer_id": "67890"}
    )
    webhook_url: str = Field(
        ...,
        description="URL для отправки webhook уведомления о статусе платежа",
        example="https://example.com/webhooks/payment"
    )


class PaymentCreateResponse(BaseModel):
    """Ответ при создании платежа"""
    
    model_config = {
        "from_attributes": True
    }

    id: UUID = Field(
        ...,
        description="Уникальный идентификатор платежа",
        example="123e4567-e89b-12d3-a456-426614174000"
    )
    status: PaymentStatus = Field(
        ...,
        description="Текущий статус платежа",
        example="PENDING"
    )
    created_at: str = Field(
        ...,
        description="Дата и время создания платежа в формате ISO 8601",
        example="2026-03-28T10:30:00Z"
    )


class PaymentGetInfoResponse(BaseModel):
    """Полная информация о платеже"""
    
    model_config = {
        "from_attributes": True
    }

    id: UUID = Field(
        ...,
        description="Уникальный идентификатор платежа",
        example="123e4567-e89b-12d3-a456-426614174000"
    )
    amount: float = Field(
        ...,
        description="Сумма платежа",
        example=1000.50
    )
    currency: Currency = Field(
        ...,
        description="Валюта платежа",
        example="USD"
    )
    description: str = Field(
        ...,
        description="Описание платежа",
        example="Оплата заказа #12345"
    )
    additional_info: dict = Field(
        ...,
        description="Дополнительные метаданные платежа",
        example={"order_id": "12345", "customer_id": "67890"}
    )
    status: PaymentStatus = Field(
        ...,
        description="Текущий статус платежа (PENDING, SUCCESS, FAILED)",
        example="SUCCESS"
    )
    idempotency_key: str = Field(
        ...,
        description="Ключ идемпотентности для предотвращения дублирования платежей",
        example="unique-key-123"
    )
    webhook_url: str = Field(
        ...,
        description="URL для webhook уведомлений",
        example="https://example.com/webhooks/payment"
    )
    created_at: str = Field(
        ...,
        description="Дата и время создания платежа",
        example="2026-03-28T10:30:00Z"
    )
    processed_at: str | None = Field(
        None,
        description="Дата и время обработки платежа (null если еще не обработан)",
        example="2026-03-28T10:31:00Z"
    )


class PaymentProcessingMessage(BaseModel):
    """Сообщение для обработки платежа в очереди RabbitMQ"""
    
    payment_id: UUID = Field(
        ...,
        description="Идентификатор платежа для обработки"
    )
    amount: float = Field(
        ...,
        description="Сумма платежа"
    )
    currency: Currency = Field(
        ...,
        description="Валюта платежа"
    )
    description: str = Field(
        ...,
        description="Описание платежа"
    )
    metadata: dict = Field(
        ...,
        description="Дополнительная информация о платеже"
    )
    webhook_url: str = Field(
        ...,
        description="URL для уведомления о результате обработки"
    )


class WebHookNotification(BaseModel):
    """Уведомление о результате обработки платежа"""
    
    payment_id: UUID = Field(
        ...,
        description="Идентификатор обработанного платежа"
    )
    status: PaymentStatus = Field(
        ...,
        description="Финальный статус платежа"
    )
    amount: float = Field(
        ...,
        description="Сумма платежа"
    )
    currency: Currency = Field(
        ...,
        description="Валюта платежа"
    )
    processed_at: str = Field(
        ...,
        description="Дата и время обработки платежа"
    )