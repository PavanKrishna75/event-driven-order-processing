import json
import os
import uuid
import pika
from models import Order

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
EXCHANGE_NAME = "orders"
ROUTING_KEY_ORDER_CREATED = "order.created"

def _get_connection():
    params = pika.URLParameters(RABBITMQ_URL)
    return pika.BlockingConnection(params)

def publish_order_created(order: Order):
    connection = None
    try:
        connection = _get_connection()
        channel = connection.channel()
        channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type="topic", durable=True)
        message = {
            "message_id": str(uuid.uuid4()),
            "event_type": "order.created",
            "order_id": order.id,
            "customer_email": order.customer_email,
            "item": order.item,
            "amount": order.amount,
            "status": order.status.value,
        }
        channel.basic_publish(
            exchange=EXCHANGE_NAME,
            routing_key=ROUTING_KEY_ORDER_CREATED,
            body=json.dumps(message),
            properties=pika.BasicProperties(content_type="application/json", delivery_mode=2),
        )
        print(f"Published order.created for order_id={order.id}")
    finally:
        if connection and connection.is_open:
            connection.close()
