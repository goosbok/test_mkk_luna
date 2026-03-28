class GeneralPaymentError(Exception):
    """Base class for payment-related errors."""
    pass


class PaymentIsExistsError(GeneralPaymentError):
    """Raised when a payment with the same idempotency key already exists."""
    def __init__(self, idempotency_key):
        self.idempotency_key = idempotency_key
        super().__init__(f"Payment with idempotency key '{idempotency_key}' already exists.")

class CantSendPaymentToProviderError(GeneralPaymentError):
    """Raised when there is an error sending payment data to the provider."""
    def __init__(self, message="Failed to send payment data to the provider"):
        super().__init__(message)

class PaymentNotFoundError(GeneralPaymentError):
    """Raised when a payment is not found."""
    pass