import asyncio
import pickle
from io import BytesIO

import aio_pika
from websockets.asyncio.server import ServerConnection, serve
from websockets.exceptions import ConnectionClosed

from incident_system.notifications.common import QUEUE_NAME, RABBITMQ_URL


clients: set[ServerConnection] = set()


class EventUnpickler(pickle.Unpickler):
    def find_class(self, module: str, name: str):
        # Событию достаточно встроенных типов: словаря, строк и числа.
        raise pickle.UnpicklingError(f"Недопустимый объект: {module}.{name}")


async def websocket_handler(websocket: ServerConnection) -> None:
    clients.add(websocket)
    print("Notification Service: WebSocket-клиент подключён")

    try:
        async for raw in websocket:
            data = EventUnpickler(BytesIO(raw)).load()
            print("Сервер получил от клиента:", data)
    except ConnectionClosed:
        pass
    finally:
        clients.discard(websocket)
        print("Notification Service: WebSocket-клиент отключён")


async def send_notification(event: dict) -> bool:
    notification = {
        "event": event["event"],
        "message": (
            f"Создан инцидент {event['number']}: "
            f"{event['title']} (приоритет: {event['priority']})"
        ),
    }

    print(
        "Notification Service: сформировано уведомление:",
        notification["message"],
    )

    message = pickle.dumps(notification)

    delivered_any = False
    for client in clients.copy():
        try:
            await client.send(message)
            delivered_any = True
        except Exception:
            clients.discard(client)

    return delivered_any


async def consume_events() -> None:
    connection = await aio_pika.connect(RABBITMQ_URL)

    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(
            QUEUE_NAME,
            durable=True,
        )
 
        print("Notification Service: ожидание событий из RabbitMQ")

        async with queue.iterator() as queue_iterator:
            async for message in queue_iterator:
                try:
                    event = EventUnpickler(BytesIO(message.body)).load()
                    if not isinstance(event, dict):
                        raise ValueError("Ожидался словарь")
                    for key in ("event", "number", "title", "priority"):
                        if key not in event:
                            raise ValueError("Нет поля " + key)
                except Exception:
                    await message.reject(requeue=False)
                    continue

                try:
                    delivered = await send_notification(event)
                except Exception as error:
                    print("Notification Service: ошибка отправки:", error)
                    delivered = False

                if delivered:
                    await message.ack()
                else:
                    await asyncio.sleep(5)
                    await message.nack(requeue=True)


async def main() -> None:
    async with serve(websocket_handler, "0.0.0.0", 8765):
        print("Notification Service: WebSocket запущен на порту 8765")
        await consume_events()


if __name__ == "__main__":
    asyncio.run(main())
