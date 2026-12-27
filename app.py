"""Streamlit frontend for Telecom Order Lifecycle App."""

import streamlit as st
import requests

from core.config import settings

# Page configuration
st.set_page_config(
    page_title="Telecom Order Lifecycle",
    page_icon="📱",
    layout="centered",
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


def api_request(method: str, endpoint: str, json_data: dict = None, token: str = None):
    """Make API request"""
    url = f"{API_BASE}{endpoint}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    response = requests.request(method, url, headers=headers, json=json_data)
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
        login_btn = st.form_submit_button("Login", use_container_width=True)
    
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
    if st.button("Register", type="secondary"):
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
        st.markdown("")
        reg_btn = st.form_submit_button("Create Account", use_container_width=True)
    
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
    if st.button("Login", type="secondary"):
        st.session_state.current_page = "login"
        st.rerun()


def show_dashboard():
    """Display dashboard after login"""
    st.sidebar.title(f"👋 Welcome, {st.session_state.user['username']}!")
    
    if st.sidebar.button("Logout"):
        clear_auth()
        st.session_state.current_page = "login"
        st.rerun()
    
    st.sidebar.markdown("---")
    # Use safe default if current_page not in list
    pages = ["Dashboard", "Order BT Fibre", "My Orders", "Order Details"]
    safe_index = 0
    if st.session_state.current_page in pages:
        safe_index = pages.index(st.session_state.current_page)
    
    page = st.sidebar.radio(
        "Navigation",
        pages,
        index=safe_index,
    )
    
    # Only update if page changed
    if page != st.session_state.current_page:
        st.session_state.current_page = page
        st.rerun()
    
    # Main content based on page
    if page == "Dashboard":
        st.header("📊 Dashboard")
        st.markdown("""
        Welcome to the Telecom Order Lifecycle Management System.
        Use the sidebar to navigate through different features.
        """)
        
        if st.session_state.token:
            response = api_request("GET", "/api/v1/orders", token=st.session_state.token)
            if response.status_code == 200:
                orders = response.json()
                st.info(f"You have {len(orders)} orders in the system")
            else:
                st.warning("Could not load orders")
    
    elif page == "Order BT Fibre":
        show_bt_fibre_order_form()
    
    elif page == "My Orders":
        st.header("📋 My Orders")
        
        if st.session_state.token:
            response = api_request("GET", "/api/v1/orders", token=st.session_state.token)
            if response.status_code == 200:
                orders = response.json()
                if orders:
                    for order in orders:
                        status_class = f"status-{order['status']}"
                        st.markdown(f"""
                        <div class="card">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <div>
                                    <strong>Order #{order['id']}</strong>
                                    <p style="margin: 0; color: var(--text-secondary); font-size: 0.85rem;">
                                        {order['phone_number']} • {order['plan_type']}
                                    </p>
                                </div>
                                <span class="status-badge {status_class}">{order['status'].title()}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("No orders found")
            else:
                st.warning("Could not load orders")
    
    elif page == "Order Details":
        st.header("📄 Order Details")
        
        if st.session_state.token:
            response = api_request("GET", "/api/v1/orders", token=st.session_state.token)
            if response.status_code == 200:
                orders = response.json()
                if orders:
                    order_ids = [o['id'] for o in orders]
                    selected_id = st.selectbox(
                        "Select Order",
                        order_ids,
                        format_func=lambda x: f"Order #{x}",
                        label_visibility="collapsed"
                    )
                    
                    selected_order = next((o for o in orders if o['id'] == selected_id), None)
                    
                    if selected_order:
                        status_class = f"status-{selected_order['status']}"
                        
                        st.markdown(f"""
                        <div class="card">
                            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem;">
                                <h3 style="margin: 0; color: var(--text-primary);">Order #{selected_order['id']}</h3>
                                <span class="status-badge {status_class}">{selected_order['status'].title()}</span>
                            </div>
                            
                            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem 2rem; margin-bottom: 1.5rem;">
                                <div>
                                    <p style="margin: 0.5rem 0; color: var(--text-secondary); font-size: 0.85rem;">Phone</p>
                                    <p style="margin: 0; font-weight: 500;">{selected_order['phone_number']}</p>
                                </div>
                                <div>
                                    <p style="margin: 0.5rem 0; color: var(--text-secondary); font-size: 0.85rem;">Plan</p>
                                    <p style="margin: 0; font-weight: 500;">{selected_order['plan_type']}</p>
                                </div>
                            </div>
                            
                            <div style="margin-bottom: 1.5rem;">
                                <p style="margin: 0.5rem 0; color: var(--text-secondary); font-size: 0.85rem;">Accessories</p>
                                <p style="margin: 0;">{', '.join(selected_order.get('accessories', [])) or 'None'}</p>
                            </div>
                            
                            <div style="margin-bottom: 1.5rem;">
                                <p style="margin: 0.5rem 0; color: var(--text-secondary); font-size: 0.85rem;">Status</p>
                                <p style="margin: 0; font-weight: 500; color: var(--primary-color);">{selected_order['status'].title()}</p>
                            </div>
                            
                            <div style="margin-bottom: 1.5rem;">
                                <p style="margin: 0.5rem 0; color: var(--text-secondary); font-size: 0.85rem;">Created</p>
                                <p style="margin: 0; font-weight: 500;">{selected_order['created_at']}</p>
                            </div>
                            
                            <div style="margin-top: 1.5px; border-top: 1px solid #E2E8F0;">
                                <p style="margin: 0; color: var(--text-secondary); font-size: 0.85rem;">Updated</p>
                                <p style="margin: 0; font-weight: 500;">{selected_order['updated_at']}</p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("No orders available")
            else:
                st.warning("Could not load orders")


def show_bt_fibre_order_form():
    """Display BT Fibre order form"""
    st.header("📦 OpenReach BT Fibre Order")
    st.markdown("---")
    
    with st.form(key="bt_fibre_order_form"):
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
        submit_btn = st.form_submit_button("Place Order", type="primary", use_container_width=True)
    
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
                "customer_id": st.session_state.user["id"],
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
            st.session_state.current_page = "My Orders"
            st.rerun()
        else:
            try:
                err = response.json()
                st.error(f"❌ {err.get('detail', 'Failed to place order')}")
            except:
                st.error("❌ Failed to place order")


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
        show_dashboard()


if __name__ == "__main__":
    main()