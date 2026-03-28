import asyncio
import random
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

import httpx

from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Payment, PaymentStatus, Currency
from database.schemas import PaymentProcessingMessage, WebHookNotification


class PaymentProcessor:    
    def __init__(self):
        self.http_client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        await self.http_client.aclose()
    
    async def _emulate_payment_processing(self) -> PaymentStatus:
        # случайная задержка
        delay = random.uniform(2.0, 5.0)
        await asyncio.sleep(delay)
        
        # 0.9 вероятность успеха
        if random.random() < 0.9:
            return PaymentStatus.SUCCEEDED
        else:
            return PaymentStatus.FAILED
    
    async def _send_webhook(
        self,
        webhook_url: str,
        payment_id: UUID,
        status: PaymentStatus,
        amount: float,
        currency: Currency,
    ):
        payload = WebHookNotification(
            payment_id=payment_id,
            status=status,
            amount=amount,
            currency=currency,
            processed_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        )
        
        try:
            response = await self.http_client.post(
                webhook_url,
                json=payload.model_dump_json(),
                headers={"Content-Type": "application/json"},
            )
            response.raise_for_status()
            print(f"webhook отправлен успешно на {webhook_url} для платежа {payment_id}")
        except Exception as e:
            # тут обработать если вебхук не долетел
            raise
    
    async def process_payment(
        self,
        session: AsyncSession,
        message: PaymentProcessingMessage,
    ) -> Optional[Payment]:
        payment_id = message.payment_id
        
        payment = await session.get(Payment, payment_id)
        
        if not payment:
            return None
        
        if payment.status in (PaymentStatus.SUCCEEDED, PaymentStatus.FAILED):
            return payment
                
        new_status = await self._emulate_payment_processing()
        
        payment.status = new_status
        payment.processed_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        
        # Commit делается автоматически при выходе из get_session() контекст-менеджера
        
        if message.webhook_url:
            try:
                await self._send_webhook(
                    webhook_url=message.webhook_url,
                    payment_id=payment.id,
                    status=payment.status,
                    amount=message.amount,
                    currency=message.currency,
                )
            except Exception as e:
                print(f"Не удалось отправить webhook для платежа {payment_id}: {e}")
        
        return payment
