import mysql.connector
from mysql.connector import Error
import streamlit as st


def get_mysql_connection():
    try:
        conn = mysql.connector.connect(
            host="192.168.12.23",
            user="mppk",
            password="mppk",
            database="db_mppk",
            port=3306
        )

        if conn.is_connected():
            return conn

    except Error as e:
        st.error(f"MySQL Connection Error: {e}")
        return None


# 🔍 FUNCTION UNTUK TEST KONEKSI
def test_mysql_connection():
    conn = get_mysql_connection()

    if conn:
        st.success("✅ Berhasil terkoneksi ke MySQL (db_mppk)")
        
        # Test simple query
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT DATABASE();")
            db_name = cursor.fetchone()
            st.info(f"Terkoneksi ke database: {db_name[0]}")
            cursor.close()
        except Error as e:
            st.error(f"Gagal menjalankan query test: {e}")
        
        conn.close()
    else:
        st.error("❌ Koneksi ke MySQL gagal.")
