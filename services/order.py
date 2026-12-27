from typing import List, Optional

from sqlalchemy.orm import Session

from database.crud import place_order as place_order_crud
from database.models import Order


def place_order(
    session: Session,
    customer_id: int,
    phone_number: str,
    plan_type: str,
    accessories: Optional[List[str]] = None,
    description: Optional[str] = None,
    contract_term: Optional[str] = None,
    has_existing_line: bool = False,
) -> Order:
    """Place a new order for a customer."""
    return place_order_crud(
        session=session,
        customer_id=customer_id,
        phone_number=phone_number,
        plan_type=plan_type,
        accessories=accessories,
        description=description,
        contract_term=contract_term,
        has_existing_line=has_existing_line,
    )