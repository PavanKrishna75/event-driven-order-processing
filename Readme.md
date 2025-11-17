Event-Driven Order Processing System
A fully functional event-driven microservices architecture built using Python, FastAPI, RabbitMQ, and Docker.
This project simulates a real-world order workflow:
-Order Service receives an order
- Publishes order.created event
- Payment Service consumes the event and processes the payment
- Publishes payment.succeeded or payment.failed
- Notification Service consumes payment events and logs notifications
The system demonstrates decoupled communication, event routing, and asynchronous processing across microservices.

🧱 Microservices
1.Order Service:
- Python + FastAPI
- SQLite database
- Exposes REST API
- Publishes order.created to RabbitMQ



2: Payment Service:
Python + Pika
Consumes order.created
Simulates payments (80% success)
Publishes either:
payment.succeeded
payment.failed

3: Notification Service
Python + Pika
Subscribes to:
payment.succeeded
payment.failed
Logs user notification (success or failure)

RabbitMQ Messaging
Uses a topic exchange named: orders

🛠 Tech Stack
Python 3
FastAPI
SQLAlchemy
RabbitMQ (topic exchange)
Pika
Docker / Docker Compose


💻 Setup & Run Instructions
1. Clone the repository
git clone https://github.com/<your-username>/event-driven-order-processing.git
cd event-driven-order-processing
2. Start RabbitMQ
docker compose up -d rabbitmq
RabbitMQ Dashboard:
➡ http://localhost:15672
Login: guest / guest
3. Start Order Service
cd order-service
source .venv/bin/activate
uvicorn app:app --reload --port 8000
Open API docs:
➡ http://127.0.0.1:8000/docs
4. Start Payment Service
cd payment-service
source .venv/bin/activate
python consumer.py
5. Start Notification Service
cd notification-service
source .venv/bin/activate
python consumer.py


How to Demo the System
Create an Order
Use Swagger UI:
➡ http://127.0.0.1:8000/docs
POST /orders with:
{
  "customer_email": "demo@example.com",
  "item": "Keyboard",
  "amount": 1500
}
You should see logs:
Order Service
Order created with id=1
Published order.created for order_id=1
Payment Service
Received order.created for order_id=1
Published payment.succeeded for order_id=1
Notification Service
Payment succeeded for order_id=1
Features Demonstrated
Event-driven architecture
Microservice decoupling using RabbitMQ
Topic-based routing
Independent service deployments
Asynchronous workflows
Reliable message delivery
Simple pub/sub pattern


Author
Pavan Krishna Kottachalla