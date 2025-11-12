import streamlit as st
from pymongo import MongoClient
import hashlib
import uuid

# ---------------------------
# DATABASE CONNECTION
# ---------------------------
@st.cache_resource
def get_db():
    client = MongoClient(st.secrets["mongo"]["uri"])
    db = client[st.secrets["mongo"]["db"]]
    return db

db = get_db()
users = db["users"]
products = db["products"]

# ---------------------------
# PASSWORD HASHING
# ---------------------------
def hash_password(password, salt):
    return hashlib.sha256((salt + password).encode()).hexdigest()

def create_user(name, username, password, role):
    if users.find_one({"username": username}):
        return "Username already exists"
    salt = uuid.uuid4().hex
    hashed = hash_password(password, salt)
    users.insert_one({
        "name": name,
        "username": username,
        "password": hashed,
        "salt": salt,
        "role": role
    })
    return "User created successfully"

# ---------------------------
# LOGIN VALIDATION
# ---------------------------
def login_user(username, password):
    user = users.find_one({"username": username})
    if not user:
        return None
    if hash_password(password, user["salt"]) == user["password"]:
        return user
    return None

# ---------------------------
# PAGE SETUP
# ---------------------------
st.set_page_config("Gym Accessories Store", layout="centered")
st.title("🏋️ Gym Accessories Online Store")

if "user" not in st.session_state:
    st.session_state.user = None

menu = st.sidebar.radio("Navigation", ["Login", "Admin", "User", "About"])

# ---------------------------
# LOGIN PAGE
# ---------------------------
if menu == "Login":
    st.subheader("🔐 Login Page")
    role = st.radio("Select Role", ["user", "admin"])
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        user = login_user(username, password)
        if user and user["role"] == role:
            st.session_state.user = user
            st.success(f"Welcome {user['name']}! Logged in as {role}.")
        else:
            st.error("Invalid credentials")

# ---------------------------
# ADMIN PAGE
# ---------------------------
elif menu == "Admin":
    st.subheader("🧑‍💼 Admin Dashboard")

    if not st.session_state.user or st.session_state.user["role"] != "admin":
        st.warning("Please log in as admin first in the Login page.")
    else:
        st.success(f"Logged in as Admin: {st.session_state.user['name']}")

        st.write("### ➕ Create New User")
        with st.form("create_user"):
            name = st.text_input("Full Name")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            role = st.selectbox("Role", ["user", "admin"])
            submit = st.form_submit_button("Create User")
            if submit:
                result = create_user(name, username, password, role)
                st.info(result)

        st.write("---")
        st.write("### 🧾 Existing Users:")
        all_users = list(users.find())
        for u in all_users:
            st.write(f"**{u['name']}** ({u['role']}) - {u['username']}")

        st.write("---")
        st.write("### 🏋️ Add Product")
        with st.form("add_product"):
            title = st.text_input("Product Name")
            price = st.number_input("Price (₹)", min_value=0)
            stock = st.number_input("Stock Quantity", min_value=0, step=1)
            desc = st.text_area("Description")
            submitted = st.form_submit_button("Add Product")
            if submitted:
                products.insert_one({
                    "title": title,
                    "price": price,
                    "stock": stock,
                    "description": desc
                })
                st.success("Product added successfully!")

# ---------------------------
# USER PAGE
# ---------------------------
elif menu == "User":
    st.subheader("🛒 User Shopping Page")

    if not st.session_state.user or st.session_state.user["role"] != "user":
        st.warning("Please log in as user first in the Login page.")
    else:
        st.success(f"Welcome, {st.session_state.user['name']}")

        st.write("### 💪 Available Gym Products")
        all_products = list(products.find())
        if not all_products:
            st.info("No products yet. Admin must add products.")
        else:
            for p in all_products:
                st.write(f"**{p['title']}** — ₹{p['price']}")
                st.caption(p.get("description", ""))
                st.write(f"Stock: {p.get('stock', 0)}")
                st.write("---")

# ---------------------------
# ABOUT PAGE
# ---------------------------
elif menu == "About":
    st.header("About This Project")
    st.markdown("""
    **Project:** Gym Accessories Online Store  
    **Features:**
    - Admin and User login system  
    - MongoDB Atlas connection via Streamlit secrets  
    - Admin can create users and add products  
    - Users can view available gym products  
    """)
    st.info("Future updates: Add product cart, checkout, payment integration, and analytics dashboard.")

