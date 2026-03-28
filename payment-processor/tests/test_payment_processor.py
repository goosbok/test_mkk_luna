from datetime import datetime

import pytest
from uuid import uuid4
from unittest.mock import AsyncMock, patch, MagicMock

from database.models import Payment, PaymentStatus
from database.schemas import PaymentProcessingMessage
from services.payment_processor import PaymentProcessor


@pytest.mark.asyncio
async def test_payment_processing_success():
    """Тест успешной обработки платежа"""
    processor = PaymentProcessor()
    
    session = AsyncMock()
    
    payment_id = uuid4()
    test_payment = Payment(
        id=payment_id,
        amount=1000.0,
        currency="RUB",
        status=PaymentStatus.PENDING,
        description="Test payment",
        additional_info={"test": "data"},
        idempotency_key="test-key-1",
        webhook_url=None
    )
    
    session.get.return_value = test_payment
    
    # всегда успешная обработка 
    with patch.object(processor, '_emulate_payment_processing', return_value=PaymentStatus.SUCCEEDED):
        message = PaymentProcessingMessage(
            payment_id=payment_id,
            amount=1000.0,
            currency="RUB",
            description="Test payment",
            metadata={"test": "data"},
            webhook_url=""
        )
        
        result = await processor.process_payment(session, message)
    
    assert result is not None
    assert result.status == PaymentStatus.SUCCEEDED
    assert result.processed_at is not None
    
    await processor.close()


@pytest.mark.asyncio
async def test_payment_processing_failed():
    """Тест неуспешной обработки платежа"""
    processor = PaymentProcessor()
    
    session = AsyncMock()
    
    payment_id = uuid4()
    test_payment = Payment(
        id=payment_id,
        amount=500.0,
        currency="USD",
        status=PaymentStatus.PENDING,
        description="Test failed payment",
        additional_info={},
        idempotency_key="test-key-2",
        webhook_url=None
    )
    
    session.get.return_value = test_payment
    
    # всегда неудачная обработка 
    with patch.object(processor, '_emulate_payment_processing', return_value=PaymentStatus.FAILED):
        message = PaymentProcessingMessage(
            payment_id=payment_id,
            amount=500.0,
            currency="USD",
            description="Test failed payment",
            metadata={},
            webhook_url=""
        )
        
        result = await processor.process_payment(session, message)
    
    assert result is not None
    assert result.status == PaymentStatus.FAILED
    assert result.processed_at is not None
    
    await processor.close()


@pytest.mark.asyncio
async def test_payment_not_found():
    """Тест обработки несуществующего платежа"""
    processor = PaymentProcessor()
    
    session = AsyncMock()
    session.get.return_value = None
    
    message = PaymentProcessingMessage(
        payment_id=uuid4(),
        amount=1000.0,
        currency="RUB",
        description="Non-existent payment",
        metadata={},
        webhook_url=""
    )
    
    result = await processor.process_payment(session, message)
    
    assert result is None
    
    await processor.close()


@pytest.mark.asyncio
async def test_payment_already_processed():
    """Тест обработки уже обработанного платежа"""
    processor = PaymentProcessor()
    
    session = AsyncMock()
    
    payment_id = uuid4()
    test_payment = Payment(
        id=payment_id,
        amount=1000.0,
        currency="RUB",
        status=PaymentStatus.SUCCEEDED,
        description="Already processed payment",
        additional_info={},
        idempotency_key="test-key-3",
        webhook_url=None,
        processed_at=datetime.now().isoformat()
    )
    
    session.get.return_value = test_payment
    
    message = PaymentProcessingMessage(
        payment_id=payment_id,
        amount=1000.0,
        currency="RUB",
        description="Already processed payment",
        metadata={},
        webhook_url=""
    )
    
    # до обработки доходить не должно
    with patch.object(processor, '_emulate_payment_processing') as mock_process:
        result = await processor.process_payment(session, message)
        mock_process.assert_not_called()
    
    assert result is not None
    assert result.status == PaymentStatus.SUCCEEDED
    
    await processor.close()


@pytest.mark.asyncio
async def test_payment_with_webhook():
    """Тест обработки платежа с отправкой webhook"""
    processor = PaymentProcessor()
    
    session = AsyncMock()
    
    payment_id = uuid4()
    webhook_url = "http://test.domain/webhook"
    
    test_payment = Payment(
        id=payment_id,
        amount=2000.0,
        currency="EUR",
        status=PaymentStatus.PENDING,
        description="Payment with webhook",
        additional_info={"webhook": "test"},
        idempotency_key="test-key-4",
        webhook_url=webhook_url
    )
    
    session.get.return_value = test_payment
    
    # мок HTTP
    mock_response = MagicMock()
    mock_response.raise_for_status = MagicMock()
    
    with patch.object(processor, '_emulate_payment_processing', return_value=PaymentStatus.SUCCEEDED):
        with patch.object(processor.http_client, 'post', return_value=mock_response) as mock_post:
            message = PaymentProcessingMessage(
                payment_id=payment_id,
                amount=2000.0,
                currency="EUR",
                description="Payment with webhook",
                metadata={"webhook": "test"},
                webhook_url=webhook_url
            )
            
            result = await processor.process_payment(session, message)
            
            # проверяем, что webhook был отправлен
            mock_post.assert_called_once()
            call_args = mock_post.call_args
            assert call_args[0][0] == webhook_url
    
    assert result is not None
    assert result.status == PaymentStatus.SUCCEEDED
    
    await processor.close()


@pytest.mark.asyncio
async def test_payment_webhook_failure():
    """Тест обработки платежа с ошибкой отправки webhook"""
    processor = PaymentProcessor()
    
    session = AsyncMock()
    
    payment_id = uuid4()
    webhook_url = "http://test.domain/webhook"
    
    test_payment = Payment(
        id=payment_id,
        amount=1500.0,
        currency="RUB",
        status=PaymentStatus.PENDING,
        description="Payment with failing webhook",
        additional_info={},
        idempotency_key="test-key-5",
        webhook_url=webhook_url
    )
    
    session.get.return_value = test_payment
    

    with patch.object(processor, '_emulate_payment_processing', return_value=PaymentStatus.SUCCEEDED):
        with patch.object(processor.http_client, 'post', side_effect=Exception("error")):
            message = PaymentProcessingMessage(
                payment_id=payment_id,
                amount=1500.0,
                currency="RUB",
                description="Payment with failing webhook",
                metadata={},
                webhook_url=webhook_url
            )
            
            result = await processor.process_payment(session, message)
    
    assert result is not None
    assert result.status == PaymentStatus.SUCCEEDED
    
    await processor.close()


@pytest.mark.skip(reason="Тест для проверки статусов, работает не быстро, проверка только перед продом")
@pytest.mark.asyncio
async def test_emulate_payment_processing():
    """Тест возвращаются определенные статусы"""
    processor = PaymentProcessor()
    
    for _ in range(5):
        status = await processor._emulate_payment_processing()
        assert status in (PaymentStatus.SUCCEEDED, PaymentStatus.FAILED)
    
    await processor.close()
