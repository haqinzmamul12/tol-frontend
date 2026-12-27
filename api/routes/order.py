from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.crud import get_orders, get_order, update_order_status
from database.models import get_db
from api.schemas.order import OrderCreate, OrderResponse, OrderStatusUpdate
from services.order import place_order as place_order_service


router = APIRouter(prefix="/orders")


@router.post("", response_model=OrderResponse)
def place_order(order: OrderCreate, db: Session = Depends(get_db)):
    """Place a new order."""
    return place_order_service(
        session=db,
        customer_id=1,  # Default customer ID - in real app, use authenticated user
        phone_number=order.phone_number,
        plan_type=order.plan_type,
        accessories=order.accessories,
        description=order.description,
        contract_term=order.contract_term,
        has_existing_line=order.has_existing_line,
    )


@router.get("")
def list_orders(customer_id: int = 1, db: Session = Depends(get_db)):
    """List orders, optionally filtered by customer."""
    orders = get_orders(db, customer_id=customer_id)
    return orders


@router.get("/{order_id}")
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get order by ID."""
    db_order = get_order(db, order_id)
    if not db_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    return db_order


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(order_id: int, status_update: OrderStatusUpdate, db: Session = Depends(get_db)):
    """Update order status."""
    result = update_order_status(db, order_id, status_update.status)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    return result