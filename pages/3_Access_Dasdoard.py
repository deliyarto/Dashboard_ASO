import streamlit as st
import pandas as pd
import plotly.express as px

from utils.db_access import get_access_connection


# ==========================
# PAGE CONFIG
# ==========================
st.set_page_config(
    page_title="Access Dashboard",
    page_icon="🗂️",
    layout="wide"
)

st.title("🗂️ MS Access Dynamic Dashboard Builder")
st.divider()


# ==========================
# CEK SESSION STATE
# ==========================
access_path = st.session_state.get("access_path")
access_tables = st.session_state.get("access_tables")

if not access_path:
    st.error(
        "❌ File MS Access belum dipilih.\n\n"
        "Silakan pilih file di menu **Tes Koneksi** terlebih dahulu."
    )
    st.stop()

st.success(f"📄 File Aktif: {access_path}")

if not access_tables:
    st.warning("Tidak ada tabel di file MS Access")
    st.stop()


# ==========================
# PILIH TABEL
# ==========================
selected_table = st.selectbox(
    "Pilih Tabel (MS Access):",
    access_tables
)

if not selected_table:
    st.stop()


# ==========================
# LOAD DATA (LIMIT!)
# ==========================
LIMIT = 50000  # guardrail performa

@st.cache_data(show_spinner=True)
def load_access_data(path, table, limit):
    conn = get_access_connection(path)
    query = f"SELECT TOP {limit} * FROM [{table}]"
    df = pd.read_sql(query, conn)
    conn.close()
    return df


df = load_access_data(access_path, selected_table, LIMIT)

st.subheader("📋 Preview Data")
st.dataframe(df, use_container_width=True)
st.divider()


# ==========================
# 🎛 PIVOT FILTER
# ==========================
st.subheader("🎛 Pivot Filter")

filter_columns = st.multiselect(
    "Pilih Kolom Untuk Filter:",
    df.columns.tolist()
)

filtered_df = df.copy()

for col in filter_columns:
    unique_values = (
        df[col]
        .dropna()
        .unique()
        .tolist()
    )

    selected_values = st.multiselect(
        f"Filter {col}",
        unique_values,
        default=unique_values
    )

    filtered_df = filtered_df[
        filtered_df[col].isin(selected_values)
    ]

st.info(f"Jumlah data setelah filter: {len(filtered_df)}")
st.divider()


# ==========================
# 📊 CHART BUILDER & RESULT
# ==========================
st.subheader("📊 Chart Builder & Dashboard Result")

builder_col, result_col = st.columns([1, 2])


# ==========================
# CHART BUILDER
# ==========================
with builder_col:
    st.markdown("### 🎛 Chart Builder")

    all_cols = filtered_df.columns.tolist()
    numeric_cols = filtered_df.select_dtypes(
        include=["int64", "float64"]
    ).columns.tolist()

    x_axis = st.selectbox(
        "X-Axis:",
        all_cols
    )

    if numeric_cols:
        y_axis = st.selectbox(
            "Y-Axis:",
            numeric_cols + ["__COUNT__"]
        )
    else:
        y_axis = "__COUNT__"
        st.info("Tidak ada kolom numerik → COUNT mode")

    agg_function = st.selectbox(
        "Agregasi:",
        ["SUM", "AVG", "COUNT"]
    )

    chart_type = st.selectbox(
        "Jenis Grafik:",
        ["Bar", "Line", "Pie"]
    )

    sort_order = st.selectbox(
        "Urutan Data:",
        ["Descending", "Ascending"]
    )


# ==========================
# DASHBOARD RESULT
# ==========================
with result_col:
    st.markdown("### 📈 Dashboard Result")

    if x_axis:
        if y_axis == "__COUNT__" or agg_function == "COUNT":
            df_grouped = (
                filtered_df
                .groupby(x_axis)
                .size()
                .reset_index(name="count")
            )
            value_col = "count"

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
                fig = px.bar(df_grouped, x=x_axis, y=value_col)
            elif chart_type == "Line":
                fig = px.line(df_grouped, x=x_axis, y=value_col)
            else:
                fig = px.pie(df_grouped, names=x_axis, values=value_col)

            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Silakan pilih X-Axis")
