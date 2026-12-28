import streamlit as st
import psycopg2
import hashlib
import secrets
import hmac


def get_connection():
    return psycopg2.connect(**st.secrets["postgres"])


def create_users_table():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS transitpulse_users (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(150) NOT NULL,
                    email VARCHAR(255) UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        conn.commit()
    finally:
        conn.close()


def hash_password(password):
    salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        600000
    ).hex()

    return f"{salt}${hashed}"


def verify_password(password, stored_hash):
    try:
        salt, original_hash = stored_hash.split("$")

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            600000
        ).hex()

        return hmac.compare_digest(new_hash, original_hash)
    except (ValueError, AttributeError):
        return False


def register_user(name, email, password):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO transitpulse_users
                (name, email, password_hash)
                VALUES (%s, %s, %s)
            """, (name, email, hash_password(password)))

        conn.commit()
        return True

    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        return False

    finally:
        conn.close()


def authenticate_user(email, password):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, name, email, password_hash
                FROM transitpulse_users
                WHERE email = %s
            """, (email,))

            user = cur.fetchone()

        if user and verify_password(password, user[3]):
            return {
                "id": user[0],
                "name": user[1],
                "email": user[2]
            }

        return None

    finally:
        conn.close()


def require_login():

    create_users_table()

    if "auth_user" not in st.session_state:

        st.title("🚌 TransitPulse")
        st.subheader("Welcome!")

        login_tab, register_tab = st.tabs(
            ["Login", "Create Account"]
        )

        with login_tab:
            with st.form("login_form"):
                email = st.text_input("Email")
                password = st.text_input(
                    "Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Login",
                    type="primary",
                    use_container_width=True
                )

                if submitted:
                    user = authenticate_user(
                        email.strip().lower(),
                        password
                    )

                    if user:
                        st.session_state["auth_user"] = user
                        st.rerun()
                    else:
                        st.error("Invalid email or password.")

        with register_tab:
            with st.form("register_form"):
                name = st.text_input("Full Name")
                email = st.text_input("Email")
                password = st.text_input(
                    "Password",
                    type="password"
                )
                confirm = st.text_input(
                    "Confirm Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create Account",
                    type="primary",
                    use_container_width=True
                )

                if submitted:
                    if not name.strip() or not email.strip():
                        st.error("Please enter your name and email.")

                    elif password != confirm:
                        st.error("Passwords do not match.")

                    elif len(password) < 10:
                        st.error("Password must contain at least 10 characters.")

                    else:
                        success = register_user(
                            name.strip(),
                            email.strip().lower(),
                            password
                        )

                        if success:
                            st.success(
                                "Account created! Please log in."
                            )
                        else:
                            st.error(
                                "This email is already registered."
                            )

        st.stop()

    user = st.session_state["auth_user"]

    with st.sidebar:
        st.success(f"Welcome, {user['name']}")

        st.caption(user["email"])

        if st.button("Logout", use_container_width=True):
            del st.session_state["auth_user"]
            st.rerun()

    return user