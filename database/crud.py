from database.models import User, Order
from datetime import datetime


# User functions
def get_user_by_username(session, username):
    """Get user by username from database"""
    return session.query(User).filter(User.username == username).first()


def get_user_by_email(session, email):
    """Get user by email from database"""
    return session.query(User).filter(User.email == email).first()


def create_user(session, username, email, hashed_password):
    """Create new user in database"""
    db_user = User(username=username, email=email, hashed_password=hashed_password)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def hash_password(password):
    """Hash password using SHA-256"""
    import hashlib
    salt = "telecom-salt-2024"
    return hashlib.sha256((password + salt).encode()).hexdigest()


def verify_password(password, hashed_password):
    """Verify password against stored hash"""
    return hash_password(password) == hashed_password


# Order functions
def get_orders(session, customer_id=None):
    """Get orders, optionally filtered by customer_id."""
    query = session.query(Order)
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    return query.all()


def get_order(session, order_id):
    """Get order by ID."""
    return session.query(Order).filter(Order.id == order_id).first()


def place_order(session, customer_id, phone_number, plan_type, accessories=None, description=None, contract_term=None, has_existing_line=False):
    """Create a new order."""
    from datetime import datetime
    # Convert accessories list to comma-separated string for SQLite storage
    if accessories:
        accessories_str = ",".join(accessories)
    else:
        accessories_str = None
    db_order = Order(
        customer_id=customer_id,
        phone_number=phone_number,
        plan_type=plan_type,
        status="placed",
        accessories=accessories_str,  # Store as comma-separated string in DB
        description=description,
        contract_term=contract_term,
        has_existing_line=has_existing_line,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    session.add(db_order)
    session.commit()
    session.refresh(db_order)
    return db_order


def update_order_status(session, order_id, new_status):
    """Update order status with validation."""
    # Valid status transitions
    valid_transitions = {
        "placed": ["confirmed", "cancelled"],
        "confirmed": ["processing"],
        "processing": ["shipping", "cancelled"],
        "shipping": ["delivered", "cancelled"],
        "delivered": [],  # Terminal state
        "cancelled": [],  # Terminal state
    }
    
    order = get_order(session, order_id)
    if not order:
        return None
    
    # Validate transition
    current_status = order.status
    allowed_next = valid_transitions.get(current_status, [])
    if new_status not in allowed_next:
        return None  # Invalid transition
    
    order.status = new_status
    order.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(order)
    return order