import os

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost/")
QUEUE_NAME = "incident_notifications"
WEBSOCKET_URL = "ws://localhost:8765"
