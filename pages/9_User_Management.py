import streamlit as st
import pandas as pd

from utils.auth import require_role, hash_password
from utils.db_postgres import get_postgres_connection


# ==========================
# PAGE CONFIG
# ==========================
st.set_page_config(
    page_title="User Management",
    page_icon="👥",
    layout="wide"
)

st.title("👥 User Management")
st.divider()

# ==========================
# ACCESS CONTROL
# ==========================
require_role("admin")


# ==========================
# LOAD USERS
# ==========================
def load_users():
    conn = get_postgres_connection()
    df = pd.read_sql("""
        SELECT
            user_id,
            username,
            full_name,
            role,
            is_active,
            created_at
        FROM users
        ORDER BY created_at DESC
    """, conn)
    conn.close()
    return df


users_df = load_users()

st.subheader("📋 Daftar User")
st.dataframe(users_df, use_container_width=True)

st.divider()


# ==========================
# CREATE USER
# ==========================
st.subheader("➕ Tambah User")

with st.form("create_user_form"):
    col1, col2 = st.columns(2)

    with col1:
        username = st.text_input("Username")
        full_name = st.text_input("Full Name")

    with col2:
        password = st.text_input("Password", type="password")
        role = st.selectbox(
            "Role",
            ["admin", "analyst", "viewer", "aso_only", "access_only"]
        )

    submit = st.form_submit_button("Create User")

    if submit:
        if not username or not password:
            st.warning("Username & password wajib diisi")
        else:
            conn = get_postgres_connection()
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    INSERT INTO users
                    (username, full_name, password_hash, role)
                    VALUES (%s, %s, %s, %s)
                """, (
                    username,
                    full_name,
                    hash_password(password),
                    role
                ))

                conn.commit()
                st.success("✅ User berhasil dibuat")
                st.rerun()

            except Exception as e:
                conn.rollback()
                st.error(f"❌ Gagal membuat user: {e}")

            finally:
                cursor.close()
                conn.close()


st.divider()


# ==========================
# UPDATE / DISABLE USER
# ==========================
st.subheader("✏️ Update / Disable User")

selected_user = st.selectbox(
    "Pilih User",
    users_df["username"].tolist()
)

user_row = users_df[
    users_df["username"] == selected_user
].iloc[0]

with st.form("update_user_form"):
    col1, col2 = st.columns(2)

    with col1:
        new_full_name = st.text_input(
            "Full Name",
            user_row["full_name"]
        )
        new_role = st.selectbox(
            "Role",
            ["admin", "analyst", "viewer", "aso_only", "access_only"],
            index=["admin", "analyst", "viewer", "aso_only", "access_only"]
            .index(user_row["role"])
        )

    with col2:
        is_active = st.checkbox(
            "Active",
            value=user_row["is_active"]
        )

    submit_update = st.form_submit_button("Update User")

    if submit_update:
        conn = get_postgres_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE users
                SET
                    full_name = %s,
                    role = %s,
                    is_active = %s
                WHERE user_id = %s
            """, (
                new_full_name,
                new_role,
                is_active,
                int(user_row["user_id"])
            ))

            conn.commit()
            st.success("✅ User berhasil diupdate")
            st.rerun()

        except Exception as e:
            conn.rollback()
            st.error(f"❌ Update gagal: {e}")

        finally:
            cursor.close()
            conn.close()
