# Login.py
import streamlit as st
from utils.auth import authenticate_user, login

# ==========================
# PAGE CONFIG
# ==========================
st.set_page_config(
    page_title="Login Dashboard",
    page_icon="🔐",
    layout="centered"
)

# ==========================
# AUTO REDIRECT
# ==========================
if st.session_state.get("authenticated"):
    st.switch_page("pages/1_Dashboard_SO.py")  # ubah ke dashboard utama kamu

# ==========================
# UI
# ==========================
st.markdown(
    """
    <h2 style="text-align:center;">🔐 Dashboard Login</h2>
    <p style="text-align:center; color:gray;">
    Silakan login untuk melanjutkan
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()

# ==========================
# LOGIN FORM
# ==========================
with st.form("login_form"):
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    submit = st.form_submit_button("Login")

    if submit:
        if not username or not password:
            st.warning("⚠ Username dan password wajib diisi")
        else:
            user = authenticate_user(username, password)

            if user:
                login(user)
                st.success("✅ Login berhasil")
                st.switch_page("pages/1_Dashboard_SO.py")
            else:
                st.error("❌ Username atau password salah")

# ==========================
# FOOTER
# ==========================
st.markdown(
    """
    <div style="text-align:center; margin-top:40px; color:gray;">
        © 2026 Dashboard System
    </div>
    """,
    unsafe_allow_html=True
)
