import psycopg2
import streamlit as st


# 🔹 FUNCTION KONEKSI
def get_postgres_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="postgres",
            user="postgres",
            password="sghc230",
            port=5432
        )
        return conn

    except Exception as e:
        st.error(f"PostgreSQL Connection Error: {e}")
        return None


# 🔹 FUNCTION TEST KONEKSI
def test_postgres_connection():
    conn = get_postgres_connection()

    if conn:
        st.success("✅ Berhasil terkoneksi ke PostgreSQL")

        try:
            cursor = conn.cursor()
            cursor.execute("SELECT current_database();")
            db_name = cursor.fetchone()
            st.info(f"Terkoneksi ke database: {db_name[0]}")

            # Optional: cek jumlah tabel
            cursor.execute("""
                SELECT count(*)
                FROM information_schema.tables
                WHERE table_schema = 'public';
            """)
            total_tables = cursor.fetchone()
            st.write(f"Jumlah tabel di schema public: {total_tables[0]}")

            cursor.close()

        except Exception as e:
            st.error(f"Gagal menjalankan query test: {e}")

        conn.close()
    else:
        st.error("❌ Koneksi ke PostgreSQL gagal.")
