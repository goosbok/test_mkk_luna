"""
Примеры для эндпоинта создания платежа
"""

CREATE_PAYMENT_REQUEST_EXAMPLES = {
    "order_payment": {
        "summary": "Оплата заказа",
        "description": "Пример оплаты заказа в рублях",
        "value": {
            "amount": 1500.00,
            "currency": "RUB",
            "description": "Оплата заказа #12345",
            "metadata": {
                "order_id": "12345",
                "customer_id": "67890",
                "product": "Premium subscription"
            },
            "webhook_url": "https://example.com/webhooks/payment"
        }
    },
    "subscription": {
        "summary": "Оплата подписки",
        "description": "Пример оплаты месячной подписки в долларах",
        "value": {
            "amount": 99.99,
            "currency": "USD",
            "description": "Оплата подписки на месяц",
            "metadata": {
                "subscription_id": "sub_2024_03",
                "user_email": "user@example.com",
                "plan": "monthly"
            },
            "webhook_url": "https://myapp.com/api/payment-callback"
        }
    },
    "balance_deposit": {
        "summary": "Пополнение баланса",
        "description": "Пример пополнения баланса пользователя в евро",
        "value": {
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
    }
}

CREATE_PAYMENT_RESPONSE_EXAMPLE = {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "status": "pending",
    "created_at": "2026-03-28T10:30:00Z"
}

CREATE_PAYMENT_ERROR_400 = {
    "detail": "Amount must be greater than 0"
}

CREATE_PAYMENT_ERROR_409 = {
    "detail": "Payment with this idempotency key already exists"
}
