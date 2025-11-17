import json
import os
import pika

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
EXCHANGE_NAME = "orders"
QUEUE_NAME = "notification.payments"
ROUTING_KEYS = ["payment.succeeded", "payment.failed"]

def get_connection():
    params = pika.URLParameters(RABBITMQ_URL)
    return pika.BlockingConnection(params)

def handle_notification(message):
    order_id = message["order_id"]
    status = message["status"]
    if status == "PAID":
        print(f"Payment succeeded for order_id={order_id}")
    else:
        print(f"Payment failed for order_id={order_id}")

def main():
    connection = get_connection()
    channel = connection.channel()
    channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type="topic", durable=True)
    channel.queue_declare(queue=QUEUE_NAME, durable=True)

    for key in ROUTING_KEYS:
        channel.queue_bind(queue=QUEUE_NAME, exchange=EXCHANGE_NAME, routing_key=key)

    channel.basic_qos(prefetch_count=1)

    print(f"Notification Service listening on queue '{QUEUE_NAME}'")

    def callback(ch, method, properties, body):
        message = json.loads(body)
        handle_notification(message)
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(queue=QUEUE_NAME, on_message_callback=callback)
    try:
        channel.start_consuming()
    except KeyboardInterrupt:
        pass
    finally:
        if connection and connection.is_open:
            connection.close()

if __name__ == "__main__":
    main()
