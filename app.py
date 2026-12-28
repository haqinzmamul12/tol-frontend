"""Streamlit frontend for Telecom Order Lifecycle App."""

import sys
sys.path.insert(0, r'E:\project-workspace\tol-backend')

import streamlit as st
import requests

from core.config import settings

# Page configuration
st.set_page_config(
    page_title="Telecom Order Lifecycle",
    page_icon="📱",
    layout="wide",
)

# Backend API base URL from config
API_BASE = settings.api_base_url


def init_session_state():
    """Initialize session state if not already set"""
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
    if "user" not in st.session_state:
        st.session_state.user = None
    if "token" not in st.session_state:
        st.session_state.token = None
    if "current_page" not in st.session_state:
        st.session_state.current_page = "login"


def set_auth(token: str, user: dict):
    """Set authentication state"""
    st.session_state.logged_in = True
    st.session_state.token = token
    st.session_state.user = user


def clear_auth():
    """Clear authentication state"""
    st.session_state.logged_in = False
    st.session_state.user = None
    st.session_state.token = None


def api_request(method: str, endpoint: str, json_data: dict = None, token: str = None, customer_id: int = None):
    """Make API request"""
    url = f"{API_BASE}{endpoint}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    params = {}
    if customer_id:
        params["customer_id"] = customer_id
    
    response = requests.request(method, url, headers=headers, json=json_data, params=params)
    return response


def show_login_page():
    """Display login page with vertical form"""
    st.title("🔐 Login")
    st.markdown("---")
    
    # Login form - vertical, one column
    with st.form(key="login_form"):
        st.markdown("### Account Login")
        st.markdown("")
        
        # Username field
        st.text_input(
            "Username",
            placeholder="Enter your username",
            key="login_user",
            label_visibility="visible"
        )
        
        # Password field
        st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            key="login_pass",
            label_visibility="visible"
        )
        
        # Submit button
        st.markdown("")
        login_btn = st.form_submit_button("Login", use_container_width=True, key="login_btn")
    
    if login_btn:
        if not st.session_state.login_user or not st.session_state.login_pass:
            st.error("Please enter both username and password")
            return
        
        with st.spinner("Logging in..."):
            response = api_request("POST", "/api/v1/login", json_data={
                "username": st.session_state.login_user,
                "password": st.session_state.login_pass
            })
        
        if response.status_code == 200:
            data = response.json()
            set_auth(data["access_token"], {
                "id": 1,
                "username": st.session_state.login_user,
                "email": "test@example.com"
            })
            st.session_state.current_page = "dashboard"
            st.rerun()
        else:
            try:
                err = response.json()
                st.error(err.get("detail", "Login failed"))
            except:
                st.error("Login failed. Please check your credentials.")
    
    st.markdown("---")
    st.caption("Don't have an account? Register below.")
    
    # Register button that switches to register page
    if st.button("Register", type="secondary", key="register_btn"):
        st.session_state.current_page = "register"
        st.rerun()


def show_register_page():
    """Display register page with vertical form"""
    st.title("📝 Register")
    st.markdown("---")
    
    # Register form - vertical, one column
    with st.form(key="register_form"):
        st.markdown("### Create Account")
        st.markdown("")
        
        # Username field
        st.text_input(
            "Username",
            placeholder="Choose a username",
            key="reg_user",
            label_visibility="visible"
        )
        
        # Email field
        st.text_input(
            "Email",
            placeholder="example@telecom.com",
            key="reg_email",
            label_visibility="visible"
        )
        
        # Password field
        st.text_input(
            "Password",
            type="password",
            placeholder="Create a password",
            key="reg_pass",
            label_visibility="visible"
        )
        
        # Confirm password field
        st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Confirm your password",
            key="reg_conf",
            label_visibility="visible"
        )
        
        # Submit button
        reg_btn = st.form_submit_button("Create Account", use_container_width=True, key="reg_form_submit")
    
    if reg_btn:
        # Validate passwords match
        if st.session_state.reg_pass != st.session_state.reg_conf:
            st.error("Passwords do not match")
            return
        
        # Validate password length
        if len(st.session_state.reg_pass) < 6:
            st.error("Password must be at least 6 characters")
            return
        
        with st.spinner("Creating account..."):
            response = api_request("POST", "/api/v1/register", json_data={
                "username": st.session_state.reg_user,
                "email": st.session_state.reg_email,
                "password": st.session_state.reg_pass
            })
        
        if response.status_code == 200:
            st.success("Registration successful! Please login.")
            st.session_state.current_page = "login"
            st.rerun()
        else:
            try:
                err = response.json()
                st.error(err.get("detail", "Registration failed"))
            except:
                st.error("Registration failed. Username may already exist.")
    
    st.markdown("---")
    st.caption("Already have an account? Login below.")
    
    # Login button that switches to login page
    if st.button("Login", type="secondary", key="login_link_btn"):
        st.session_state.current_page = "login"
        st.rerun()


def show_dashboard():
    """Display dashboard reporting board with 2-button navigation"""
    st.sidebar.title(f"👋 Welcome, {st.session_state.user['username']}!")
    
    if st.sidebar.button("Logout", key="sidebar_logout_btn"):
        clear_auth()
        st.session_state.current_page = "login"
        st.rerun()
    
    st.sidebar.markdown("---")
    if st.sidebar.button("My Orders", use_container_width=True, key="my_orders_btn"):
        st.session_state.current_page = "my_orders"
        st.rerun()
    
    if st.sidebar.button("Place Order", use_container_width=True, key="place_order_btn"):
        st.session_state.current_page = "place_order"
        st.rerun()

    st.title("📊 Order Management Dashboard")
    st.markdown("---")
    st.write("Place a new order or open **My Orders** to track an existing order.")


def show_place_order_form():
    """Display the place order form as part of dashboard"""
    st.sidebar.title(f"👋 Welcome, {st.session_state.user['username']}!")
    if st.sidebar.button("Logout", key="place_order_logout_btn"):
        clear_auth()
        st.session_state.current_page = "login"
        st.rerun()
    if st.sidebar.button("My Orders", key="place_order_my_orders_btn"):
        st.session_state.current_page = "my_orders"
        st.rerun()
    if st.sidebar.button("Dashboard", key="place_order_dashboard_btn"):
        st.session_state.current_page = "dashboard"
        st.rerun()

    st.header("📦 OpenReach BT Fibre Order")
    st.markdown("---")
    
    with st.form(key="place_order_form"):
        st.markdown("### Order OpenReach BT Fibre Connectivity")
        st.markdown("")
        
        # Customer info
        col1, col2 = st.columns(2)
        
        with col1:
            customer_name = st.text_input(
                "Customer Name",
                placeholder="John Smith",
                label_visibility="collapsed"
            )
            
            customer_address = st.text_area(
                "Delivery Address",
                placeholder="123 High Street, London, UK",
                height=100,
                label_visibility="collapsed"
            )
        
        with col2:
            customer_phone = st.text_input(
                "Customer Phone",
                placeholder="+44 7700 900123",
                label_visibility="collapsed"
            )
            
            customer_email = st.text_input(
                "Customer Email",
                placeholder="john.smith@email.com",
                label_visibility="collapsed"
            )
        
        # Fibre package type - 3-4 options
        st.markdown("### Fibre Package")
        st.markdown("")
        fibre_package = st.selectbox(
            "Select Fibre Package",
            [
                "Standard Fibre (FTTC) - Up to 80Mbps",
                "Superfast Fibre (FTTP) - Up to 300Mbps", 
                "Ultrafast Fibre - Up to 500Mbps",
                "Gigabit Fibre - Up to 1Gbps"
            ],
            label_visibility="collapsed"
        )
        
        # Contract term
        contract_term = st.selectbox(
            "Contract Term",
            ["12 months", "18 months", "24 months"],
            label_visibility="collapsed"
        )
        
        # Existing line or new install
        st.markdown("### Existing Connection")
        has_existing_line = st.checkbox(
            "I already have an OpenReach line installed",
            label_visibility="collapsed"
        )
        
        # Accessories
        st.markdown("### Additional Services")
        accessories = st.multiselect(
            "Add-on Services",
            ["Static IP Address", "WiFi Router", "Extended Warranty", "Priority Support"],
            default=[],
            label_visibility="collapsed"
        )
        
        # Submit button
        st.markdown("")
        submit_btn = st.form_submit_button("Place Order", type="primary", use_container_width=True, key="submit_order_btn")
    
    if submit_btn:
        # Validate required fields
        if not customer_name:
            st.error("Customer name is required")
            return
        
        if not customer_address:
            st.error("Delivery address is required")
            return
        
        if not customer_phone:
            st.error("Customer phone is required")
            return
        
        if not customer_email:
            st.error("Customer email is required")
            return
        
        # Determine plan type from fibre package
        plan_type_map = {
            "Standard Fibre (FTTC) - Up to 80Mbps": "fttc",
            "Superfast Fibre (FTTP) - Up to 300Mbps": "fttp", 
            "Ultrafast Fibre - Up to 500Mbps": "ultrafast",
            "Gigabit Fibre - Up to 1Gbps": "gigabit"
        }
        plan_type = plan_type_map.get(fibre_package, "fttc")
        
        with st.spinner("Placing order..."):
            response = api_request("POST", "/api/v1/orders", json_data={
                "customer_id": st.session_state.user["id"],  # Use logged-in user's ID
                "phone_number": customer_phone,
                "plan_type": plan_type,
                "accessories": [a for a in accessories],  # Convert to list
                "description": f"OpenReach BT {fibre_package} order for {customer_name}",
                "contract_term": contract_term,
                "has_existing_line": has_existing_line
            }, token=st.session_state.token)
        
        if response.status_code == 200:
            order = response.json()
            st.success(
                f"✅ Order #{order['id']} placed successfully!\n"
                f"Package: {fibre_package}\n"
                f"Status: {order['status']}"
            )
            st.session_state.current_page = "my_orders"
            st.rerun()
        else:
            try:
                err = response.json()
                st.error(f"❌ {err.get('detail', 'Failed to place order')}")
            except:
                st.error("❌ Failed to place order")


def show_my_orders_page():
    """Display the user's orders as cards with links to their tracking details."""
    st.title("📋 Order Management Dashboard")
    st.caption("Review your orders and trace their latest status.")
    
    st.sidebar.title(f"👋 Welcome, {st.session_state.user['username']}!")
    
    if st.sidebar.button("Logout", key="sidebar_logout_btn2"):
        clear_auth()
        st.session_state.current_page = "login"
        st.rerun()
    
    if st.sidebar.button("Dashboard", key="dashboard_btn2", help="Go back to dashboard"):
        st.session_state.current_page = "dashboard"
        st.rerun()
    
    if st.session_state.token:
        response = api_request("GET", "/api/v1/orders", token=st.session_state.token, customer_id=st.session_state.user["id"])
        if response.status_code == 200:
            orders = response.json()
            
            if orders:
                st.markdown(f"**{len(orders)} order{'s' if len(orders) != 1 else ''}**")
                
                cards_per_row = 3
                for start in range(0, len(orders), cards_per_row):
                    card_columns = st.columns(cards_per_row)
                    for column, order in zip(
                        card_columns, orders[start:start + cards_per_row]
                    ):
                        with column:
                            with st.container(border=True):
                                st.markdown(f"**Order #{order['id']}**")
                                st.caption(
                                    f"{_format_status(order.get('status'))} · "
                                    f"{_format_order_date(order.get('created_at'))}"
                                )
                                st.write(_format_plan_name(order.get("plan_type")))
                                st.caption(
                                    f"Phone: {order.get('phone_number', 'Not provided')}"
                                )
                                if st.button(
                                    "Trace Order",
                                    key=f"trace_order_{order['id']}",
                                    use_container_width=True,
                                ):
                                    st.session_state.selected_order_id = order["id"]
                                    st.session_state.current_page = "order_details"
                                    st.rerun()
            else:
                st.info("No orders found. Use Place Order to create your first order.")
                if st.button("Place an Order", key="place_first_order_btn"):
                    st.session_state.current_page = "place_order"
                    st.rerun()
            
            # Back button
            if st.button("← Back to Dashboard", key="back_to_dashboard_btn"):
                st.session_state.current_page = "dashboard"
                st.rerun()
        else:
            st.warning("Could not load orders")
            
            if st.button("← Back to Dashboard", key="back_to_dashboard_btn3"):
                st.session_state.current_page = "dashboard"
                st.rerun()
    else:
        st.warning("Could not load orders")
        
        if st.button("← Back to Dashboard", key="back_to_dashboard_btn3"):
            st.session_state.current_page = "dashboard"
            st.rerun()


def show_order_details():
    """Fetch and display the selected order's tracking status and details."""
    st.title("📦 Track Your Order")
    
    st.sidebar.title(f"👋 Welcome, {st.session_state.user['username']}!")
    
    if st.sidebar.button("Logout", key="sidebar_logout_btn3"):
        clear_auth()
        st.session_state.current_page = "login"
        st.rerun()
    
    if st.sidebar.button("Dashboard", key="dashboard_btn3", help="Go back to dashboard"):
        st.session_state.current_page = "dashboard"
        st.rerun()
    
    selected_id = st.session_state.get("selected_order_id")
    
    if st.session_state.token and selected_id:
        response = api_request(
            "GET",
            f"/api/v1/orders/{selected_id}",
            token=st.session_state.token,
        )
        if response.status_code == 200:
            order = response.json()
            status = str(order.get("status", "")).lower()
            st.subheader(f"Order #{order.get('id', selected_id)}")
            st.write(f"Current status: **{_format_status(status)}**")

            if status == "cancelled":
                st.error("This order was cancelled.")
            else:
                status_steps = [
                    ("placed", "Order placed"),
                    ("confirmed", "Confirmed"),
                    ("processing", "Processing"),
                    ("shipping", "Shipped"),
                    ("delivered", "Delivered"),
                ]
                current_step = next(
                    (index for index, (step, _) in enumerate(status_steps) if step == status),
                    -1,
                )
                if current_step >= 0:
                    st.progress(
                        (current_step + 1) / len(status_steps),
                        text=f"{status_steps[current_step][1]}",
                    )
                    timeline_cols = st.columns(len(status_steps))
                    for index, label in enumerate(label for _, label in status_steps):
                        with timeline_cols[index]:
                            if index < current_step:
                                st.success(f"✓ {label}")
                            elif index == current_step:
                                st.info(f"● {label}")
                            else:
                                st.caption(f"○ {label}")
                else:
                    st.warning(f"Order status: {_format_status(status)}")

            accessories = order.get("accessories") or []
            if isinstance(accessories, str):
                accessories = [item for item in accessories.split(",") if item]

            st.divider()
            st.subheader("Order details")
            with st.container(border=True):
                detail_left, detail_right = st.columns(2)
                with detail_left:
                    st.write("**Plan**")
                    st.write(_format_plan_name(order.get("plan_type")))
                    st.write("**Phone number**")
                    st.write(order.get("phone_number") or "Not provided")
                    st.write("**Contract term**")
                    st.write(order.get("contract_term") or "Not specified")
                    st.write("**Placed**")
                    st.write(_format_order_date(order.get("created_at")))
                with detail_right:
                    st.write("**Accessories**")
                    st.write(", ".join(accessories) if accessories else "None")
                    st.write("**Existing line**")
                    st.write("Yes" if order.get("has_existing_line") else "No")
                    st.write("**Last updated**")
                    st.write(_format_order_date(order.get("updated_at")))
                if order.get("description"):
                    st.write("**Order notes**")
                    st.write(order["description"])
        elif response.status_code == 404:
            st.error("That order could not be found.")
        else:
            st.error(f"Could not load order details (HTTP {response.status_code}).")
    else:
        st.info("Choose an order from My Orders to view its tracking details.")
    
    # Back button
    if st.button("← Back to My Orders", key="back_to_my_orders_btn"):
        st.session_state.current_page = "my_orders"
        st.rerun()


def _format_status(status):
    """Format an API order status for display."""
    return str(status or "unknown").replace("_", " ").title()


def _format_plan_name(plan_type):
    """Convert the stored plan code into a customer-friendly label."""
    plan_names = {
        "fttc": "Standard Fibre (FTTC)",
        "fttp": "Superfast Fibre (FTTP)",
        "ultrafast": "Ultrafast Fibre",
        "gigabit": "Gigabit Fibre",
    }
    return plan_names.get(str(plan_type or "").lower(), _format_status(plan_type))


def _format_order_date(value):
    """Format API datetime values consistently without assuming their type."""
    if not value:
        return "Not available"
    return str(value).replace("T", " ")


def main():
    """Main entry point"""
    init_session_state()
    
    # Determine which page to show based on session state
    if not st.session_state.logged_in:
        if st.session_state.current_page == "login":
            show_login_page()
        elif st.session_state.current_page == "register":
            show_register_page()
    else:
        current_page = st.session_state.current_page
        if current_page == "my_orders":
            show_my_orders_page()
        elif current_page == "order_details":
            show_order_details()
        elif current_page == "place_order":
            show_place_order_form()
        else:
            show_dashboard()


if __name__ == "__main__":
    main()