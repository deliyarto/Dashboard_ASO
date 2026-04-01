# utils/auth.py
import streamlit as st
import bcrypt
from utils.db_postgres import get_postgres_connection


# ==========================
# PASSWORD UTILS
# ==========================
def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


# ==========================
# AUTH FUNCTIONS
# ==========================
def authenticate_user(username: str, password: str):
    conn = get_postgres_connection()
    if not conn:
        return None

    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_id, username, full_name, password_hash, role
        FROM users
        WHERE username = %s
          AND is_active = TRUE
    """, (username,))

    row = cursor.fetchone()
    cursor.close()
    conn.close()

    if not row:
        return None

    user_id, username, full_name, password_hash, role = row

    if verify_password(password, password_hash):
        return {
            "user_id": user_id,
            "username": username,
            "full_name": full_name,
            "role": role
        }

    return None


# ==========================
# SESSION HELPERS
# ==========================
def login(user: dict):
    st.session_state["authenticated"] = True
    st.session_state["user"] = user
    st.session_state["role"] = user["role"]


def logout():
    for k in [
        "authenticated",
        "user",
        "role",
        "access_path",
        "access_tables"
    ]:
        st.session_state.pop(k, None)


def require_login():
    if not st.session_state.get("authenticated"):
        st.error("🔒 Silakan login terlebih dahulu")
        st.stop()


def require_role(*allowed_roles):
    require_login()
    if st.session_state.get("role") not in allowed_roles:
        st.error("⛔ Anda tidak memiliki hak akses")
        st.stop()
