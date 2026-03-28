from faststream.rabbit import RabbitBroker
from settings import RABBITMQ_URL

broker = RabbitBroker(RABBITMQ_URL)

class RabbitMQProducer:
    """Publisher для отправки сообщений в RabbitMQ"""
    
    def __init__(self, broker: RabbitBroker):
        self._broker = broker
    
    async def publish_payment(self, message: str):
        """Публикация события payment.new в очередь"""
        await self._broker.publish(
            message=message,
            queue="payments.new",
        )

def get_rabbitmq_producer() -> RabbitMQProducer:
    return RabbitMQProducer(broker)
