import streamlit as st
import pandas as pd


def _set_default_state(df: pd.DataFrame) -> None:
    numeric_features = [
        "X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8", "Y1", "Y2"
    ]

    defaults = {
        "page_nav": "Dashboard Overview",
        "orientation_filter": sorted(df["X6"].dropna().unique().tolist()),
        "glazing_filter": sorted(df["X8"].dropna().unique().tolist()),
        "x1_range": (float(df["X1"].min()), float(df["X1"].max())),
        "x2_range": (float(df["X2"].min()), float(df["X2"].max())),
        "y1_range": (float(df["Y1"].min()), float(df["Y1"].max())),
        "y2_range": (float(df["Y2"].min()), float(df["Y2"].max())),
        "heatmap_features": numeric_features.copy(),
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def sidebar_filters(df: pd.DataFrame):
    _set_default_state(df)

    st.sidebar.markdown(
        """
        <style>
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B1120 0%, #111827 100%);
            border-right: 2px solid #1E3A8A;
        }

        .sidebar-container {
            background: rgba(30, 41, 59, 0.65);
            padding: 20px;
            border-radius: 20px;
            border: 1px solid rgba(125,211,252,0.25);
            box-shadow: 0px 0px 18px rgba(125,211,252,0.10);
            margin-top: 10px;
        }

        .sidebar-title {
            color: #7DD3FC;
            font-size: 32px;
            font-weight: 800;
            line-height: 1.2;
            margin-bottom: 8px;
            text-shadow:
                0px 0px 5px rgba(125,211,252,0.9),
                0px 0px 12px rgba(56,189,248,0.8),
                0px 0px 22px rgba(56,189,248,0.5);
        }

        .sidebar-subtitle {
            color: #CBD5E1;
            font-size: 14px;
            margin-bottom: 18px;
        }

        .filter-title {
            color: white;
            font-size: 20px;
            font-weight: 700;
            margin-bottom: 14px;
        }

        div[data-baseweb="select"] {
            background-color: #0F172A !important;
            border-radius: 14px !important;
            border: 1px solid #38BDF8 !important;
            box-shadow: 0px 0px 10px rgba(56,189,248,0.15);
        }

        .stTextInput input {
            background-color: #0F172A !important;
            color: white !important;
            border-radius: 12px !important;
            border: 1px solid #38BDF8 !important;
        }

        label {
            color: white !important;
            font-weight: 600 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(
        """
        <div class="sidebar-container">
            <div class="sidebar-title">🏢 Smart Building Energy</div>
            <div class="sidebar-subtitle">Professional Energy Analytics Dashboard</div>
            <div class="filter-title">Dashboard Filters</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard Overview",
            "Charts & Visualizations",
            "Dataset Explorer",
        ],
        key="page_nav",
    )

    st.sidebar.multiselect(
        "Orientation (X6)",
        options=sorted(df["X6"].dropna().unique().tolist()),
        key="orientation_filter",
    )

    st.sidebar.multiselect(
        "Glazing Area Distribution (X8)",
        options=sorted(df["X8"].dropna().unique().tolist()),
        key="glazing_filter",
    )

    st.sidebar.slider(
        "Relative Compactness (X1)",
        float(df["X1"].min()),
        float(df["X1"].max()),
        key="x1_range",
    )

    st.sidebar.slider(
        "Surface Area (X2)",
        float(df["X2"].min()),
        float(df["X2"].max()),
        key="x2_range",
    )

    st.sidebar.slider(
        "Heating Load (Y1)",
        float(df["Y1"].min()),
        float(df["Y1"].max()),
        key="y1_range",
    )

    st.sidebar.slider(
        "Cooling Load (Y2)",
        float(df["Y2"].min()),
        float(df["Y2"].max()),
        key="y2_range",
    )

    st.sidebar.multiselect(
        "Features for Correlation Heatmap",
        options=["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8", "Y1", "Y2"],
        key="heatmap_features",
    )

    if st.sidebar.button("Reset Filters", use_container_width=True):
        st.session_state["orientation_filter"] = sorted(df["X6"].dropna().unique().tolist())
        st.session_state["glazing_filter"] = sorted(df["X8"].dropna().unique().tolist())
        st.session_state["x1_range"] = (float(df["X1"].min()), float(df["X1"].max()))
        st.session_state["x2_range"] = (float(df["X2"].min()), float(df["X2"].max()))
        st.session_state["y1_range"] = (float(df["Y1"].min()), float(df["Y1"].max()))
        st.session_state["y2_range"] = (float(df["Y2"].min()), float(df["Y2"].max()))
        st.session_state["heatmap_features"] = ["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8", "Y1", "Y2"]
        st.rerun()

    filtered_df = df.copy()

    selected_orientations = st.session_state["orientation_filter"]
    selected_glazing = st.session_state["glazing_filter"]

    if selected_orientations:
        filtered_df = filtered_df[filtered_df["X6"].isin(selected_orientations)]

    if selected_glazing:
        filtered_df = filtered_df[filtered_df["X8"].isin(selected_glazing)]

    x1_min, x1_max = st.session_state["x1_range"]
    x2_min, x2_max = st.session_state["x2_range"]
    y1_min, y1_max = st.session_state["y1_range"]
    y2_min, y2_max = st.session_state["y2_range"]

    filtered_df = filtered_df[filtered_df["X1"].between(x1_min, x1_max)]
    filtered_df = filtered_df[filtered_df["X2"].between(x2_min, x2_max)]
    filtered_df = filtered_df[filtered_df["Y1"].between(y1_min, y1_max)]
    filtered_df = filtered_df[filtered_df["Y2"].between(y2_min, y2_max)]

    selected_features = st.session_state["heatmap_features"]
    if not selected_features:
        selected_features = ["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8", "Y1", "Y2"]

    return filtered_df, page, selected_features