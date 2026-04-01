import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================
# PAGE CONFIG
# ==========================
st.set_page_config(
    page_title="Excel Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Excel Dynamic Dashboard Builder")
st.divider()

# ==========================
# CEK SESSION
# ==========================
excel_path = st.session_state.get("excel_path")
excel_sheets = st.session_state.get("excel_sheets")

if not excel_path or not excel_sheets:
    st.error(
        "❌ File Excel belum dipilih.\n\n"
        "Silakan pilih & test file Excel di menu **Tes Koneksi** terlebih dahulu."
    )
    st.stop()

# ==========================
# PILIH SHEET
# ==========================
selected_sheet = st.selectbox(
    "Pilih Sheet Excel:",
    excel_sheets
)

# ==========================
# LOAD DATA
# ==========================
try:
    df = pd.read_excel(
        excel_path,
        sheet_name=selected_sheet
    )
except Exception as e:
    st.error(f"Gagal membaca Excel: {e}")
    st.stop()

LIMIT = 50000
if len(df) > LIMIT:
    st.warning(
        f"⚠️ Data terlalu besar ({len(df)} rows). "
        f"Hanya {LIMIT} row pertama digunakan."
    )
    df = df.head(LIMIT)

st.subheader("📋 Preview Data")
st.dataframe(df, use_container_width=True)
st.divider()

# ==========================
# 🎛 FILTER DINAMIS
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
# 📊 CHART BUILDER
# ==========================
st.subheader("📊 Chart Builder & Dashboard Result")

builder_col, result_col = st.columns([1, 2])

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
            "Y-Axis (Numeric):",
            numeric_cols
        )
        agg_function = st.selectbox(
            "Agregasi:",
            ["SUM", "COUNT", "AVG"]
        )
    else:
        st.info("Tidak ada kolom numerik → COUNT otomatis")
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
# 📈 RESULT
# ==========================
with result_col:
    st.markdown("### 📈 Dashboard Result")

    if x_axis:
        if agg_function == "COUNT":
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

            st.plotly_chart(
                fig,
                use_container_width=True
            )
    else:
        st.info("Silakan pilih X-Axis")