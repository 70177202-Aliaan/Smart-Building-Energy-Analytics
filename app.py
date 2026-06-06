from pathlib import Path

import pandas as pd
import streamlit as st

from charts import (
    show_dashboard_overview,
    show_charts_page,
    show_dataset_explorer,
)
from filters import sidebar_filters


st.set_page_config(
    page_title="Smart Building Energy Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .stApp {
        background:
            radial-gradient(circle at top right, rgba(56,189,248,0.12), transparent 30%),
            radial-gradient(circle at bottom left, rgba(34,197,94,0.10), transparent 28%),
            linear-gradient(135deg, #050816 0%, #0B1120 52%, #111827 100%);
    }

    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 100%;
    }

    h1, h2, h3 {
        color: #7DD3FC !important;
        font-weight: 800 !important;
        text-shadow: 0 0 10px rgba(125,211,252,0.25);
    }

    div[data-testid="metric-container"] {
        background: rgba(15, 23, 42, 0.78) !important;
        border: 1px solid rgba(56,189,248,0.25) !important;
        border-radius: 18px !important;
        padding: 14px !important;
        box-shadow: 0 0 20px rgba(56,189,248,0.08);
    }

    div[data-testid="metric-container"] [data-testid="stMetricLabel"] {
        color: #E0F2FE !important;
        font-weight: 700 !important;
    }

    div[data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-weight: 800 !important;
    }

    .stDataFrame {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(56,189,248,0.20);
    }

    .hero-card {
        background: rgba(15, 23, 42, 0.72);
        border: 1px solid rgba(56,189,248,0.18);
        border-radius: 24px;
        padding: 24px 26px;
        box-shadow: 0 0 24px rgba(56,189,248,0.08);
    }

    .hero-title {
        font-size: 3.1rem;
        line-height: 1.05;
        margin: 0;
        color: #7DD3FC;
        font-weight: 900;
        text-shadow: 0 0 12px rgba(125,211,252,0.25);
    }

    .hero-subtitle {
        font-size: 1.03rem;
        color: #CBD5E1;
        margin-top: 12px;
        line-height: 1.7;
        max-width: 900px;
    }

    .hero-pill {
        display: inline-block;
        padding: 6px 12px;
        border-radius: 999px;
        background: rgba(56,189,248,0.10);
        border: 1px solid rgba(56,189,248,0.22);
        color: #7DD3FC;
        font-size: 0.85rem;
        font-weight: 700;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_dataset():
    base_dir = Path(__file__).resolve().parent
    data_dir = base_dir / "data"

    if not data_dir.exists():
        raise FileNotFoundError(f"Data folder not found: {data_dir}")

    candidates = sorted(data_dir.glob("ENB2012_data.*"))
    if not candidates:
        candidates = sorted(
            [
                p
                for p in data_dir.iterdir()
                if p.is_file()
                and p.suffix.lower() in {".xlsx", ".xls", ".csv"}
            ]
        )

    if not candidates:
        raise FileNotFoundError(
            "Could not find dataset file in data/. Expected ENB2012_data.xlsx, ENB2012_data.csv, or similar."
        )

    path = candidates[0]

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        df = pd.read_excel(path, engine="openpyxl")

    expected = ["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8", "Y1", "Y2"]
    if len(df.columns) == 10 and not set(["X1", "Y2"]).issubset(df.columns):
        df.columns = expected

    return df, path.name


try:
    df, dataset_name = load_dataset()
except Exception as e:
    st.error(f"Dataset load failed: {e}")
    st.stop()

st.markdown(
    f"""
    <div class="hero-card">
        <div class="hero-pill">Smart Building Energy Analytics</div>
        <h1 class="hero-title">ENB2012 Data Visualization Dashboard</h1>
        <div class="hero-subtitle">
            Interactive exploratory analysis of the Energy Efficiency dataset.
            Compare building characteristics with heating and cooling loads using
            filters, KPI cards, advanced visualizations, and a scrollable dataset explorer.
            <br><br>
            Dataset loaded: <b>{dataset_name}</b>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

filtered_df, page, selected_features = sidebar_filters(df)

if page == "Dashboard Overview":
    show_dashboard_overview(filtered_df)

elif page == "Charts & Visualizations":
    show_charts_page(filtered_df, selected_features)

elif page == "Dataset Explorer":
    show_dataset_explorer(filtered_df, selected_features)