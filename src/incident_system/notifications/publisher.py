import pickle

import aio_pika
from aio_pika.exceptions import DeliveryError

from incident_system.notifications.common import QUEUE_NAME, RABBITMQ_URL


async def publish_event(event: dict) -> bool:
    connection = await aio_pika.connect(RABBITMQ_URL)

    async with connection:
        channel = await connection.channel(publisher_confirms=True, on_return_raises=True)
        queue = await channel.declare_queue(QUEUE_NAME, durable=True)

        message = aio_pika.Message(
            body=pickle.dumps(event),
            content_type="application/x-python-pickle",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
        )

        try:
            confirmation = await channel.default_exchange.publish(
                message,
                routing_key=queue.name,
                mandatory=True,
            )
        except DeliveryError as e:
            print("RabbitMQ не принял сообщение:", e)
            return False

        print(
            "RabbitMQ принял сообщение:",
            event["event"],
            " Ответ брокера:", confirmation,
        )
        return True