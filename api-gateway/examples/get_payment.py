"""
Примеры для эндпоинта получения информации о платеже
"""

GET_PAYMENT_RESPONSE_EXAMPLES = {
    "pending": {
        "summary": "Платеж в обработке",
        "value": {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "amount": 1500.00,
            "currency": "RUB",
            "description": "Оплата заказа #12345",
            "additional_info": {
                "order_id": "12345",
                "customer_id": "67890"
            },
            "status": "pending",
            "idempotency_key": "unique-key-123",
            "webhook_url": "https://example.com/webhooks/payment",
            "created_at": "2026-03-28T10:30:00Z",
            "processed_at": None
        }
    },
    "success": {
        "summary": "Успешный платеж",
        "value": {
            "id": "987e6543-e21b-54a3-b654-123456789abc",
            "amount": 99.99,
            "currency": "USD",
            "description": "Оплата подписки на месяц",
            "additional_info": {
                "subscription_id": "sub_2024_03",
                "user_email": "user@example.com"
            },
            "status": "success",
            "idempotency_key": "sub-payment-456",
            "webhook_url": "https://myapp.com/api/payment-callback",
            "created_at": "2026-03-28T10:30:00Z",
            "processed_at": "2026-03-28T10:31:05Z"
        }
    },
    "failed": {
        "summary": "Неудачный платеж",
        "value": {
            "id": "456e7890-a12b-34c5-d678-901234567def",
            "amount": 250.50,
            "currency": "EUR",
            "description": "Пополнение баланса",
            "additional_info": {
                "user_id": "user_123"
            },
            "status": "failed",
            "idempotency_key": "deposit-789",
            "webhook_url": "https://service.io/webhooks/payments",
            "created_at": "2026-03-28T10:30:00Z",
            "processed_at": "2026-03-28T10:30:45Z"
        }
    }
}

GET_PAYMENT_ERROR_400 = {
    "detail": "Invalid UUID format"
}

GET_PAYMENT_ERROR_404 = {
    "detail": "Payment not found"
}
