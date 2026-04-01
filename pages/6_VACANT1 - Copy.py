import streamlit as st

st.set_page_config(page_title="Otorisasi Layanan", layout="wide")

st.title("🛂 Biaya Transaksi")

st.session_state["current_page"] = "Biaya Transaksi"

st.divider()

st.warning("🚧 UNDER DEVELOPMENT")

st.markdown("""
Halaman ini sedang dalam tahap pengembangan.

Fitur yang akan tersedia:
- Persetujuan layanan peserta VALID
- Input jenis layanan
- Approval dokter / admin
- Log otorisasi
""")

st.info("Silakan kembali lagi setelah fitur ini selesai dikembangkan.")
