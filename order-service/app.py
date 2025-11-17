from typing import List
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from db import Base, SessionLocal, engine
from models import Order, OrderStatus
from events import publish_order_created

app = FastAPI(title="Order Service")
Base.metadata.create_all(bind=engine)

class OrderCreate(BaseModel):
    customer_email: EmailStr
    item: str
    amount: int

class OrderRead(BaseModel):
    id: int
    customer_email: EmailStr
    item: str
    amount: int
    status: OrderStatus

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
def health_check():
    return {"status": "ok"}

def to_order_read(order: Order) -> OrderRead:
    return OrderRead(
        id=order.id,
        customer_email=order.customer_email,
        item=order.item,
        amount=order.amount,
        status=order.status,
    )

@app.post("/orders", response_model=OrderRead, status_code=201)
def create_order(payload: OrderCreate, db: Session = Depends(get_db)):
    db_order = Order(
        customer_email=payload.customer_email,
        item=payload.item,
        amount=payload.amount,
        status=OrderStatus.PENDING,
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    print(f"Order created with id={db_order.id}")
    publish_order_created(db_order)
    return to_order_read(db_order)

@app.get("/orders", response_model=List[OrderRead])
def list_orders(db: Session = Depends(get_db)):
    orders = db.query(Order).all()
    return [to_order_read(o) for o in orders]

@app.get("/orders/{order_id}", response_model=OrderRead)
def get_order(order_id: int, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return to_order_read(order)
