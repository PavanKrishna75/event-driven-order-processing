import json
import os
import random
import time
import pika

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
EXCHANGE_NAME = "orders"
QUEUE_NAME = "payment.order-created"
ROUTING_KEY_ORDER_CREATED = "order.created"

def get_connection():
    params = pika.URLParameters(RABBITMQ_URL)
    return pika.BlockingConnection(params)

def simulate_payment(order_message):
    time.sleep(0.5)
    return random.random() < 0.8

def publish_payment_event(channel, order_message, succeeded):
    routing_key = "payment.succeeded" if succeeded else "payment.failed"
    event = {
        "event_type": routing_key,
        "order_id": order_message["order_id"],
        "customer_email": order_message["customer_email"],
        "amount": order_message["amount"],
        "status": "PAID" if succeeded else "FAILED",
    }
    channel.basic_publish(
        exchange=EXCHANGE_NAME,
        routing_key=routing_key,
        body=json.dumps(event),
        properties=pika.BasicProperties(content_type="application/json", delivery_mode=2),
    )
    print(f"Published {routing_key} for order_id={order_message['order_id']}")

def main():
    connection = get_connection()
    channel = connection.channel()
    channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type="topic", durable=True)
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    channel.queue_bind(queue=QUEUE_NAME, exchange=EXCHANGE_NAME, routing_key=ROUTING_KEY_ORDER_CREATED)
    channel.basic_qos(prefetch_count=1)

    print(f"Payment Service listening on queue '{QUEUE_NAME}'")

    def callback(ch, method, properties, body):
        message = json.loads(body)
        print(f"Received order.created for order_id={message['order_id']}")
        succeeded = simulate_payment(message)
        publish_payment_event(ch, message, succeeded)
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
