from faststream.rabbit import RabbitBroker, RabbitQueue, RabbitExchange
from faststream import FastStream

from database.db import get_session
from database.schemas import PaymentProcessingMessage
from services.payment_processor import PaymentProcessor
from settings import RABBITMQ_URL


broker = RabbitBroker(RABBITMQ_URL)

dlx = RabbitExchange("payments.dlx", durable=True)
dlq = RabbitQueue("payments.dlq", durable=True)

payments_queue = RabbitQueue(
    "payments.new",
    durable=True,
    arguments={
        "x-dead-letter-exchange": "payments.dlx",
        "x-dead-letter-routing-key": "payments.dlq",
    },
)

app = FastStream(broker)
payment_processor = PaymentProcessor()


@broker.subscriber(payments_queue, retry=3)
async def process_payment_message(raw_message: str):
    print(f"получено сообщение из очереди: {raw_message[:100]}...")
    
    try:
        message = PaymentProcessingMessage.model_validate_json(raw_message)
        print(f"сообщение валидно: payment_id={message.payment_id}")
        
        async with get_session() as session:
            payment = await payment_processor.process_payment(session, message)
            
            if payment:
                print(f"платеж {payment.id} успешно обработан: {payment.status}")
            else:
                print(f"платеж {message.payment_id} не найден")

    except Exception as e:
        print(f"ошибка обработки сообщения: {e}")
        raise


@broker.subscriber(dlq)
async def process_dlq_message(raw_message: str):
    try:
        message = PaymentProcessingMessage.model_validate_json(raw_message)
        print(f"платеж {message.payment_id} не удалось обработать после 3 попыток")
    except Exception as e:
        print(f"ошибка парсинга сообщения из DLQ: {e}")

@app.on_shutdown
async def on_shutdown():
    await payment_processor.close()