from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from database.db import transactional
from database.models import Payment, PaymentStatus
from producer import RabbitMQProducer
from errors.payment import *
from database.schemas import PaymentCreateRequest, PaymentProcessingMessage


# По хорошему организовать отдельный слой репозиториев для работы с БД, 
# а в сервисе уже юзать эти репозитории. Но что-то времени не особо да и это тестовое)

class PaymentService:
    async def _create_payment_in_db(self, transaction, idempotency_key: str, payment_data: PaymentCreateRequest) -> Payment:
        payment = Payment(
            amount=payment_data.amount,
            currency=payment_data.currency,
            status=PaymentStatus.PENDING,
            description=payment_data.description,
            additional_info=payment_data.metadata,
            idempotency_key=idempotency_key,
            webhook_url=payment_data.webhook_url
        )
        transaction.add(payment)
        await transaction.flush()
        return payment
    
    async def _get_payment_from_db(self, transaction, payment_id) -> Payment:
        payment = await transaction.get(Payment, payment_id)
        if not payment:
            raise PaymentNotFoundError(f"Payment with id {payment_id} not found")
        return payment
    
    async def _send_payment_to_provider(self, producer: RabbitMQProducer, payment: Payment):
        # тут шлю данные в брокер, чтобы не ходить лишний раз в БД консюмеру. 
        # Например, этих данных должно хватить для процессинга.
        message = PaymentProcessingMessage(
            payment_id=payment.id,
            amount=payment.amount,
            currency=payment.currency,
            description=payment.description,
            metadata=payment.additional_info,
            webhook_url=payment.webhook_url
        )
        try:
            await producer.publish_payment(message.model_dump_json())
        except Exception as e:
            raise CantSendPaymentToProviderError("Failed to send payment to provider") from e

    async def get_by_indempotency_key(self, transaction, idempotency_key) -> Payment:
        select_query = select(Payment).where(Payment.idempotency_key == idempotency_key)
        result = await transaction.execute(select_query)
        payment_row = result.scalars().first()
        return payment_row

    @transactional
    async def create_payment(
        self, 
        transaction, 
        producer: RabbitMQProducer, 
        idempotency_key: str, 
        payment_data: PaymentCreateRequest
    ) -> Payment:
        # Сначала проверяем, существует ли платеж с таким ключом
        existing_payment = await self.get_by_indempotency_key(transaction, idempotency_key)
        if existing_payment:
            return existing_payment
        
        # Если нет - создаем новый
        payment = await self._create_payment_in_db(transaction, idempotency_key, payment_data)
        await self._send_payment_to_provider(producer, payment)
        return payment

    @transactional
    async def get_payment(self, transaction, payment_id) -> Payment:
        payment = await self._get_payment_from_db(transaction, payment_id)
        return payment