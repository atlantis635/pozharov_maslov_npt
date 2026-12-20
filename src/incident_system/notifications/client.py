import asyncio
import json
import pickle

from websockets.asyncio.client import connect

from incident_system.notifications.common import WEBSOCKET_URL


async def main() -> None:
    async with connect(WEBSOCKET_URL) as websocket:
        print("Клиент подключён к Notification Service")

        async for message in websocket:
            notification = pickle.loads(message)
            print("Получено уведомление:", notification["message"])
            message = pickle.dumps("Получено")
            await websocket.send(message)


if __name__ == "__main__":
    asyncio.run(main())
