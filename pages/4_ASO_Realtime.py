import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
from streamlit_autorefresh import st_autorefresh
from utils.db_mysql import get_mysql_connection

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="ASO Realtime Monitoring",
    page_icon="🔴",
    layout="wide"
)

st.title("🔴 ASO Realtime Monitoring")
st.divider()

st_autorefresh(interval=1200000, key="refresh_data")

# =====================================================
# FUNCTION HITUNG HARI KERJA
# =====================================================
def count_working_days(start_date, end_date):
    workdays = 0
    current = start_date
    while current <= end_date:
        if current.weekday() < 5:
            workdays += 1
        current += timedelta(days=1)
    return workdays

# =====================================================
# CACHED DATA FETCHING FUNCTIONS
# =====================================================
@st.cache_data(ttl=300)
def fetch_kpi_data(start_date, end_date):
    conn = get_mysql_connection()
    if not conn: return None

    query_kpi = f"SELECT SUM(KLAIM) AS total_klaim, SUM(nilai_klaim) AS total_nilai FROM v_mntr_claim_reg WHERE DATE(CREATED_DATE) BETWEEN '{start_date}' AND '{end_date}'"
    df_kpi = pd.read_sql(query_kpi, conn)

    query_sp3 = f"SELECT SUM(SP3) AS total_sp3, SUM(KLAIM) AS total_klaim_sp3, SUM(dibayar) AS total_nilai_sp3 FROM v_mntr_sp3_prod WHERE DATE(CREATED_DATE) BETWEEN '{start_date}' AND '{end_date}'"
    df_sp3 = pd.read_sql(query_sp3, conn)

    df_total_entry = pd.read_sql(f"SELECT SUM(rcrd) AS total_entry, SUM(klaim) AS total_klaim_entry, SUM(nilai_klaim) AS total_nilai_entry FROM v_mntr_entry WHERE DATE(CREATED_DATE) BETWEEN '{start_date}' AND '{end_date}'", conn)
    df_total_verif = pd.read_sql(f"SELECT SUM(rcrd) AS total_verif, SUM(nilai_klaim) AS total_nilai_verif FROM v_mntr_verif WHERE DATE(TANGGAL_VERIFIKASI) BETWEEN '{start_date}' AND '{end_date}'", conn)

    # Tambahan: Total Klaim dari v_mntr_verif
    df_total_klaim_verif = pd.read_sql(f"SELECT SUM(klaim) AS total_klaim_verif FROM v_mntr_verif WHERE DATE(TANGGAL_VERIFIKASI) BETWEEN '{start_date}' AND '{end_date}'", conn)
    conn.close()
    return {
        "kpi": df_kpi,
        "sp3_kpi": df_sp3,
        "entry": df_total_entry,
        "verif": df_total_verif,
        "klaim_verif": df_total_klaim_verif
    }

@st.cache_data(ttl=300)
def fetch_monitoring_details(start_date, end_date):
    conn = get_mysql_connection()
    if not conn: return None

    df_klaim_daily = pd.read_sql(f"SELECT DATE(CREATED_DATE) AS TGL_ENTRY, SUM(KLAIM) AS total_klaim FROM v_mntr_claim_reg WHERE DATE(CREATED_DATE) BETWEEN '{start_date}' AND '{end_date}' GROUP BY DATE(CREATED_DATE) ORDER BY DATE(CREATED_DATE)", conn)
    df_entry = pd.read_sql(f"SELECT CREATED_BY, SUM(rcrd) AS total_entry, SUM(klaim) AS total_klaim FROM v_mntr_entry WHERE DATE(CREATED_DATE) BETWEEN '{start_date}' AND '{end_date}' GROUP BY CREATED_BY ORDER BY total_entry DESC", conn)
    # Gabungkan total_verif dan total_klaim per verifikator
    df_verif = pd.read_sql(f"SELECT VERIFICATOR, SUM(rcrd) AS total_verif, SUM(klaim) AS total_klaim FROM v_mntr_verif WHERE DATE(TANGGAL_VERIFIKASI) BETWEEN '{start_date}' AND '{end_date}' GROUP BY VERIFICATOR ORDER BY total_verif DESC", conn)
    # Query SP3 dengan KLAIM dari v_mntr_sp3_prod
    df_sp3_user = pd.read_sql(f"SELECT CREATED_BY, SUM(SP3) AS total_sp3, SUM(KLAIM) AS total_klaim FROM v_mntr_sp3_prod WHERE DATE(CREATED_DATE) BETWEEN '{start_date}' AND '{end_date}' GROUP BY CREATED_BY ORDER BY total_sp3 DESC", conn)
    # Query untuk monitoring klaim per user
    df_klaim_user = pd.read_sql(f"SELECT CREATED_BY, SUM(KLAIM) AS total_klaim FROM v_mntr_claim_reg WHERE DATE(CREATED_DATE) BETWEEN '{start_date}' AND '{end_date}' GROUP BY CREATED_BY ORDER BY total_klaim DESC", conn)

    conn.close()
    return df_klaim_daily, df_entry, df_verif, df_sp3_user, df_klaim_user

# =====================================================
# FILTER & LOGIC
# =====================================================
st.subheader("📅 Filter Periode")
periode = st.selectbox("Pilih Periode:", ["Hari Ini", "Last 7 Days", "Last 30 Days", "Custom Date"])
today = datetime.today().date()

if periode == "Hari Ini": 
    start_date = end_date = today
elif periode == "Last 7 Days": 
    start_date, end_date = today - timedelta(days=7), today
elif periode == "Last 30 Days": 
    start_date, end_date = today - timedelta(days=30), today
else:
    date_range = st.date_input("Pilih Rentang Tanggal:", [today - timedelta(days=7), today])
    if len(date_range) == 2: 
        start_date, end_date = date_range
    else: 
        st.stop()

working_days = count_working_days(start_date, end_date)

# Target Umum (Entry & Verif)
target_total_umum = working_days * 300
# Target Khusus SP3 (40 per hari)
target_total_sp3 = working_days * 40

with st.spinner('Mengambil data...'):
    res = fetch_kpi_data(start_date, end_date)
    details = fetch_monitoring_details(start_date, end_date)

if not res or not details:
    st.error("Gagal terhubung database.")
    st.stop()

# =====================================================
# KPI SUMMARY - 8 METRICS (2 BARIS)
# =====================================================

st.subheader("📊 METRICS Summary")

# Baris 1: 4 metrics
k1, k2, k3, k4 = st.columns(4)

# Format Total Nilai: responsif (Miliar, Juta, Ribu)
def format_nilai(val):
    if val is None:
        return "0"
    if val >= 1_000_000_000:
        return f"{val/1_000_000_000:.2f} M"
    elif val >= 1_000_000:
        return f"{val/1_000_000:.2f} Jt"
    elif val >= 1_000:
        return f"{val/1_000:.2f} Ribu"
    else:
        return f"{val:,.0f}"

total_nilai = res['kpi']['total_nilai'].iloc[0] or 0
nilai_entry = res['entry']['total_nilai_entry'].iloc[0] if 'total_nilai_entry' in res['entry'].columns else 0
nilai_verif = res['verif']['total_nilai_verif'].iloc[0] if 'total_nilai_verif' in res['verif'].columns else 0
nilai_sp3 = res['sp3_kpi']['total_nilai_sp3'].iloc[0] if 'total_nilai_sp3' in res['sp3_kpi'].columns else 0

k1.metric("Total Klaim (Reg)", f"{int(res['kpi']['total_klaim'].iloc[0] or 0):,}")
k2.metric("Total Klaim (Entry)", f"{int(res['entry']['total_klaim_entry'].iloc[0] or 0):,}")
k3.metric("Total Klaim (Verif)", f"{int(res['klaim_verif']['total_klaim_verif'].iloc[0] or 0):,}")
k4.metric("Total Klaim (SP3)", f"{int(res['sp3_kpi']['total_klaim_sp3'].iloc[0] or 0):,}")

# Baris 2: 4 metrics
k5, k6, k7, k8 = st.columns(4)
k5.metric("Total Nilai (Reg)", format_nilai(total_nilai))
k6.metric("Nilai Klaim Entry", format_nilai(nilai_entry))
k7.metric("Nilai Klaim Verif", format_nilai(nilai_verif))
k8.metric("Nilai Klaim SP3", format_nilai(nilai_sp3))

# Baris 3: 3 metrics (Entry, Verif, SP3)
k12, k9, k10, k11 = st.columns(4)
k12.metric("TBD", "-")
k9.metric("Total Entry", f"{int(res['entry']['total_entry'].iloc[0] or 0):,}")
k10.metric("Total Verifikasi", f"{int(res['verif']['total_verif'].iloc[0] or 0):,}")
k11.metric("Total SP3 Terbit", f"{int(res['sp3_kpi']['total_sp3'].iloc[0] or 0):,}")

st.divider()

# =====================================================
# PROCESSING FUNCTION
# =====================================================
def process_monitoring(df, col, target_val):
    if df.empty: 
        return df, 0
    avg = df[col].sum() / df.shape[0] if df.shape[0] > 0 else 0
    df["% Achievement"] = ((df[col] / target_val) * 100).round(1) if target_val > 0 else 0
    df["Rank"] = df[col].rank(method="min", ascending=False).astype(int)
    return df.sort_values(col, ascending=False), avg

# Function khusus untuk klaim tanpa target
def process_klaim_monitoring(df, col):
    if df.empty: 
        return df, 0
    avg = df[col].sum() / df.shape[0] if df.shape[0] > 0 else 0
    df["Rank"] = df[col].rank(method="min", ascending=False).astype(int)
    return df.sort_values(col, ascending=False), avg

# =====================================================
# TABS MONITORING
# =====================================================
tab1, tab2, tab3, tab4 = st.tabs(["📋 Monitoring Klaim Register", "📥 Monitoring Entry Data", "✅ Monitoring Verifikasi", "📄 Monitoring SP3"])

with tab1:
    st.subheader("📋 Monitoring Klaim per User")
    df_k, avg_k = process_klaim_monitoring(details[4].copy(), "total_klaim")
    if not df_k.empty:
        fig_k = px.bar(df_k, x="CREATED_BY", y="total_klaim", color="total_klaim", color_continuous_scale="Viridis")
        fig_k.add_hline(y=avg_k, line_dash="dash", line_color="red", annotation_text=f"Rata-rata: {avg_k:,.0f}")
        st.plotly_chart(fig_k, width='content')
        # Top Rank Klaim
        top_k = df_k.iloc[0]
        st.success(f"🏆 Top Klaim: {top_k['CREATED_BY']} ({int(top_k['total_klaim']):,} klaim)")
        st.dataframe(df_k[["Rank", "CREATED_BY", "total_klaim"]], width='content')
    else:
        st.info("Tidak ada data klaim.")

with tab2:
    st.subheader("📥 Monitoring Entry per User")
    df_e, avg_e = process_monitoring(details[1].copy(), "total_entry", target_total_umum)
    if not df_e.empty:
        # Tambahkan kolom Rerata/Hari
        df_e["Rerata/Hari"] = (df_e["total_entry"] / working_days).round(2) if working_days > 0 else 0
        fig_e = px.bar(df_e, x="CREATED_BY", y="total_entry", color="% Achievement", color_continuous_scale="RdYlGn")
        fig_e.add_hline(y=target_total_umum, line_dash="dash", line_color="blue", annotation_text=f"Target: {target_total_umum:,}")
        fig_e.add_hline(y=avg_e, line_dash="dot", line_color="orange", annotation_text=f"Rata-rata: {avg_e:,.0f}")
        st.plotly_chart(fig_e, width='content')
        # Top Rank Entry
        top_e = df_e.iloc[0]
        st.success(f"🏆 Top Entry: {top_e['CREATED_BY']} ({int(top_e['total_entry']):,} entry | {top_e['% Achievement']}%)")
        st.dataframe(df_e[["Rank", "CREATED_BY", "total_entry", "Rerata/Hari", "total_klaim", "% Achievement"]], width='content')
    else:
        st.info("Tidak ada data entry.")

with tab3:
    st.subheader("✅ Monitoring Verifikator")
    df_v, avg_v = process_monitoring(details[2].copy(), "total_verif", target_total_umum)
    if not df_v.empty:
        fig_v = px.bar(df_v, x="VERIFICATOR", y="total_verif", color="% Achievement", color_continuous_scale="RdYlGn")
        fig_v.add_hline(y=target_total_umum, line_dash="dash", line_color="blue", annotation_text=f"Target: {target_total_umum:,}")
        fig_v.add_hline(y=avg_v, line_dash="dot", line_color="orange", annotation_text=f"Rata-rata: {avg_v:,.0f}")
        st.plotly_chart(fig_v, width='content')
        # Top Rank Verifikator
        top_v = df_v.iloc[0]
        st.success(f"🏆 Top Verifikator: {top_v['VERIFICATOR']} ({int(top_v['total_verif']):,} verifikasi | {top_v['% Achievement']}%)")
        st.dataframe(df_v[["Rank", "VERIFICATOR", "total_verif", "total_klaim", "% Achievement"]], width='content')
    else:
        st.info("Tidak ada data verifikasi.")

with tab4:
    st.subheader("📄 Monitoring Produksi SP3 per User")
    df_s, avg_s = process_monitoring(details[3].copy(), "total_sp3", target_total_sp3)
    if not df_s.empty:
        fig_s = px.bar(df_s, x="CREATED_BY", y="total_sp3", color="% Achievement", color_continuous_scale="RdYlGn")
        fig_s.add_hline(y=target_total_sp3, line_dash="dash", line_color="blue", annotation_text=f"Target SP3 ({working_days} HK): {target_total_sp3:,}")
        fig_s.add_hline(y=avg_s, line_dash="dot", line_color="orange", annotation_text=f"Rata-rata: {avg_s:,.0f}")
        st.plotly_chart(fig_s, width='content')
        # Top Rank SP3
        top_s = df_s.iloc[0]
        st.success(f"🏆 Top Producer SP3: {top_s['CREATED_BY']} ({int(top_s['total_sp3']):,} SP3 | {top_s['% Achievement']}%)")
        st.dataframe(df_s[["Rank", "CREATED_BY", "total_sp3", "total_klaim", "% Achievement"]], width='content')
    else:
        st.info("Tidak ada data produksi SP3.")

