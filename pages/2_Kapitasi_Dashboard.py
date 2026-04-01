import streamlit as st
import pandas as pd
import plotly.express as px
from utils.db_postgres import get_postgres_connection


# ==========================
# PAGE CONFIG
# ==========================
st.set_page_config(
    page_title="Kapitasi Dashboard",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Kapitasi Dynamic Dashboard Builder")
st.divider()


# ==========================
# CONNECT POSTGRES
# ==========================
conn = get_postgres_connection()
if not conn:
    st.stop()

cursor = conn.cursor()


# ==========================
# AMBIL LIST TABEL
# ==========================
cursor.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public'
    ORDER BY table_name
""")

tables = [t[0] for t in cursor.fetchall()]

selected_table = st.selectbox("Pilih Tabel:", tables)

if not selected_table:
    st.stop()


# ==========================
# LOAD DATA
# ==========================
query = f'SELECT * FROM "{selected_table}" LIMIT 20000'
df = pd.read_sql(query, conn)

st.subheader("📋 Preview Data")
st.dataframe(df, use_container_width=True)
st.divider()


# ==========================
# 🎛 PIVOT FILTER SECTION
# ==========================
st.subheader("🎛 Pivot Filter")

filter_columns = st.multiselect(
    "Pilih Kolom Untuk Filter:",
    df.columns.tolist()
)

filtered_df = df.copy()

for col in filter_columns:
    unique_values = df[col].dropna().unique().tolist()

    selected_values = st.multiselect(
        f"Filter {col}",
        unique_values,
        default=unique_values
    )

    filtered_df = filtered_df[filtered_df[col].isin(selected_values)]

st.info(f"Jumlah data setelah filter: {len(filtered_df)}")
st.divider()


# ==========================
# 📊 CHART BUILDER & RESULT
# ==========================
st.subheader("📊 Chart Builder & Dashboard Result")

builder_col, result_col = st.columns([1, 2])


# ==========================
# CHART BUILDER (LEFT)
# ==========================
with builder_col:
    st.markdown("### 🎛 Chart Builder")

    all_cols = filtered_df.columns.tolist()
    numeric_cols = filtered_df.select_dtypes(
        include=["int64", "float64"]
    ).columns.tolist()

    x_axis = st.selectbox("X-Axis:", all_cols)

    has_numeric = len(numeric_cols) > 0

    if has_numeric:
        y_axis = st.selectbox(
            "Y-Axis (Numeric):",
            numeric_cols
        )

        agg_function = st.selectbox(
            "Agregasi:",
            ["SUM", "COUNT", "AVG"]
        )
    else:
        st.info("Tidak ditemukan kolom numerik → menggunakan COUNT")
        y_axis = None
        agg_function = "COUNT"

    chart_type = st.selectbox(
        "Jenis Grafik:",
        ["Bar", "Line", "Pie"]
    )

    sort_order = st.selectbox(
        "Urutan Data:",
        ["Descending", "Ascending"]
    )


# ==========================
# DASHBOARD RESULT (RIGHT)
# ==========================
with result_col:
    st.markdown("### 📈 Dashboard Result")

    if x_axis:

        # ==========================
        # AGGREGATION LOGIC
        # ==========================
        if agg_function == "COUNT":
            df_grouped = (
                filtered_df
                .groupby(x_axis)
                .size()
                .reset_index(name="COUNT")
            )
            value_col = "COUNT"

        elif agg_function == "SUM":
            df_grouped = (
                filtered_df
                .groupby(x_axis)[y_axis]
                .sum()
                .reset_index()
            )
            value_col = y_axis

        elif agg_function == "AVG":
            df_grouped = (
                filtered_df
                .groupby(x_axis)[y_axis]
                .mean()
                .reset_index()
            )
            value_col = y_axis

        ascending = sort_order == "Ascending"
        df_grouped = df_grouped.sort_values(
            by=value_col,
            ascending=ascending
        )

        if df_grouped.empty:
            st.warning("Data kosong setelah filter")
        else:
            if chart_type == "Bar":
                fig = px.bar(
                    df_grouped,
                    x=x_axis,
                    y=value_col
                )
            elif chart_type == "Line":
                fig = px.line(
                    df_grouped,
                    x=x_axis,
                    y=value_col
                )
            elif chart_type == "Pie":
                fig = px.pie(
                    df_grouped,
                    names=x_axis,
                    values=value_col
                )

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("Silakan pilih X-Axis")


# ==========================
# CLEANUP
# ==========================
cursor.close()
conn.close()
