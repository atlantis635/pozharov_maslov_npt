import asyncio
import json
import pickle


import aio_pika
from websockets import WebSocketException
from websockets.asyncio.server import ServerConnection, serve

from incident_system.notifications.common import QUEUE_NAME, RABBITMQ_URL


clients: set[ServerConnection] = set()

async def websocket_handler(websocket: ServerConnection) -> None:
    clients.add(websocket)
    try:
        async for raw in websocket:
            data = pickle.loads(raw)
            print("Сервер получил от клиента:", data)
    finally:
        clients.discard(websocket)


async def send_notification(event: dict) -> None:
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

    notification = {
        "event": event["event"],
        "message": (
            f"Создан инцидент {event['number']}: "
            f"{event['title']} (приоритет: {event['priority']})"
        ),
    }
    payload = pickle.dumps(notification)

    delivered_any = False
    for client in clients.copy():
        try:
            await client.send(payload)
            delivered_any = True
        except Exception:
            clients.discard(client)

    return delivered_any





async def consume_events() -> None:
    connection = await aio_pika.connect(RABBITMQ_URL)
    async with connection:
        channel = await connection.channel()
        queue = await channel.declare_queue(QUEUE_NAME, durable=True)

        print("Notification Service: ожидание событий из RabbitMQ")

        async with queue.iterator() as it:
            async for message in it:
                try:
                    event = pickle.loads(message.body) 
                except Exception:
                    continue

                try:
                    delivered = await send_notification(event)
                except Exception as e:
                    print("Notification Service: ошибка отправки:", e)
                    delivered = False

                if delivered:
                    await message.ack()
                else:
                    await asyncio.sleep(5)
                    await message.nack(requeue=True)

                    

                    


async def main() -> None:
    async with serve(websocket_handler, "localhost", 8765):
        print("Notification Service: WebSocket запущен на порту 8765")
        await consume_events()


if __name__ == "__main__":
    asyncio.run(main())
