import streamlit as st
import os
import pandas as pd

from utils.db_mysql import get_mysql_connection
from utils.db_postgres import get_postgres_connection
from utils.db_access import (
    get_access_connection,
    list_access_tables
)

# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="Tes Koneksi DB",
    page_icon="🩺",
    layout="wide"
)

st.title("🩺 Tes Koneksi")
st.divider()


# =====================================================
# 🔹 MYSQL (ASO)
# =====================================================
st.subheader("🔹 MySQL (ASO)")

if st.button("Test MySQL"):
    conn = get_mysql_connection()

    if conn:
        st.success("✅ MySQL Connected")

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT DATABASE();")
            db_name = cursor.fetchone()
            st.info(f"Database Aktif: {db_name[0]}")

            cursor.execute("SHOW TABLES;")
            tables = cursor.fetchall()
            st.write(f"Jumlah Tabel: {len(tables)}")

            cursor.close()
        except Exception as e:
            st.error(f"Query Error: {e}")

        conn.close()
    else:
        st.error("❌ MySQL Connection Failed")


st.divider()


# =====================================================
# 🔹 POSTGRESQL (Kapitasi)
# =====================================================
st.subheader("🔹 PostgreSQL (Kapitasi)")

if st.button("Test PostgreSQL"):
    conn = get_postgres_connection()

    if conn:
        st.success("✅ PostgreSQL Connected")

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT current_database();")
            db_name = cursor.fetchone()
            st.info(f"Database Aktif: {db_name[0]}")

            cursor.execute("""
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_schema = 'public';
            """)
            total_tables = cursor.fetchone()
            st.write(f"Jumlah Tabel (public): {total_tables[0]}")

            cursor.close()
        except Exception as e:
            st.error(f"Query Error: {e}")

        conn.close()
    else:
        st.error("❌ PostgreSQL Connection Failed")


st.divider()


# =====================================================
# 🔹 MS ACCESS (LOCAL FOLDER)
# =====================================================
st.subheader("🔹 MS Access (Local Folder)")

# ===============================
# HITUNG BASE DIRECTORY PROJECT
# pages/0_Test_Koneksi.py -> dashboard/
# ===============================
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

ACCESS_DIR = os.path.join(
    BASE_DIR,
    "data_access",
    "access_files"
)

st.caption(f"📁 Folder Access: {ACCESS_DIR}")

if not os.path.exists(ACCESS_DIR):
    st.error(f"Folder tidak ditemukan: {ACCESS_DIR}")
    st.stop()

access_files = [
    f for f in os.listdir(ACCESS_DIR)
    if f.lower().endswith((".accdb", ".mdb"))
]

if not access_files:
    st.warning("Tidak ada file MS Access di folder")
    st.stop()

selected_access_file = st.selectbox(
    "Pilih File MS Access",
    access_files
)

# ===============================
# ABSOLUTE FILE PATH (WAJIB)
# ===============================
full_access_path = os.path.abspath(
    os.path.join(ACCESS_DIR, selected_access_file)
)

st.code(full_access_path)

if st.button("Test MS Access"):
    try:
        conn = get_access_connection(full_access_path)
        tables = list_access_tables(conn)

        st.success("✅ MS Access Connected")
        st.write(f"📄 File: {selected_access_file}")
        st.write(f"📊 Jumlah Tabel: {len(tables)}")
        st.code("\n".join(tables))

        # ===============================
        # SIMPAN STATE
        # ===============================
        st.session_state["data_source"] = "access"
        st.session_state["access_path"] = full_access_path
        st.session_state["access_tables"] = tables

        conn.close()

    except Exception as e:
        st.error(f"❌ Gagal koneksi MS Access: {e}")

# =====================================================
# 🔹 EXCEL (LOCAL FOLDER)
# =====================================================
st.divider()
st.subheader("🔹 Excel (Local Folder)")

EXCEL_DIR = os.path.join(
    BASE_DIR,
    "data_access",
    "excel_files"
)

st.caption(f"📁 Folder Excel: {EXCEL_DIR}")

if not os.path.exists(EXCEL_DIR):
    st.error(f"Folder tidak ditemukan: {EXCEL_DIR}")
    st.stop()

excel_files = [
    f for f in os.listdir(EXCEL_DIR)
    if f.lower().endswith((".xlsx", ".xls"))
]

if not excel_files:
    st.warning("Tidak ada file Excel di folder")
    st.stop()

selected_excel_file = st.selectbox(
    "Pilih File Excel",
    excel_files
)

full_excel_path = os.path.abspath(
    os.path.join(EXCEL_DIR, selected_excel_file)
)

st.code(full_excel_path)

if st.button("Test Excel"):
    try:
        xls = pd.ExcelFile(full_excel_path)
        sheets = xls.sheet_names

        st.success("✅ Excel Connected")
        st.write(f"📄 File: {selected_excel_file}")
        st.write(f"📊 Jumlah Sheet: {len(sheets)}")
        st.code("\n".join(sheets))

        # ===============================
        # SIMPAN STATE
        # ===============================
        st.session_state["data_source"] = "excel"
        st.session_state["excel_path"] = full_excel_path
        st.session_state["excel_sheets"] = sheets

    except Exception as e:
        st.error(f"❌ Gagal koneksi Excel: {e}")
