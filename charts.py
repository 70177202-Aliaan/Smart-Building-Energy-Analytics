import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


PALETTE = ["#38BDF8", "#22C55E", "#F59E0B", "#A855F7", "#F43F5E", "#14B8A6"]


FEATURE_LABELS = {
    "X1": "Relative Compactness",
    "X2": "Surface Area",
    "X3": "Wall Area",
    "X4": "Roof Area",
    "X5": "Overall Height",
    "X6": "Orientation",
    "X7": "Glazing Area",
    "X8": "Glazing Area Distribution",
    "Y1": "Heating Load",
    "Y2": "Cooling Load",
}


def _style_ax(ax, title, xlabel, ylabel):
    ax.set_facecolor("#0F172A")
    ax.set_title(title, color="white", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, color="white")
    ax.set_ylabel(ylabel, color="white")
    ax.tick_params(colors="white")
    ax.grid(True, alpha=0.15, linestyle="--")
    for spine in ax.spines.values():
        spine.set_color("#38BDF8")


def _style_fig(fig):
    fig.patch.set_facecolor("#0B1120")


def show_dashboard_overview(filtered_df: pd.DataFrame):
    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
        return

    total_records = len(filtered_df)
    avg_heat = filtered_df["Y1"].mean()
    avg_cool = filtered_df["Y2"].mean()
    avg_compactness = filtered_df["X1"].mean()
    avg_surface = filtered_df["X2"].mean()
    avg_glazing = filtered_df["X7"].mean()
    max_heat = filtered_df["Y1"].max()

    st.markdown("---")
    st.markdown("### Dashboard Overview")

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.metric("Total Records", total_records)
    with c2:
        st.metric("Avg Heating Load", round(avg_heat, 2))
    with c3:
        st.metric("Avg Cooling Load", round(avg_cool, 2))
    with c4:
        st.metric("Avg Compactness", round(avg_compactness, 2))
    with c5:
        st.metric("Avg Surface Area", round(avg_surface, 2))
    with c6:
        st.metric("Max Heating Load", round(max_heat, 2))

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Heating Load Distribution")
        fig, ax = plt.subplots(figsize=(6, 4))
        _style_fig(fig)
        _style_ax(ax, "Heating Load Distribution", "Heating Load (Y1)", "Count")
        sns.histplot(filtered_df["Y1"], bins=24, kde=True, color="#38BDF8", ax=ax)
        st.pyplot(fig)

    with col2:
        st.subheader("Cooling Load Distribution")
        fig, ax = plt.subplots(figsize=(6, 4))
        _style_fig(fig)
        _style_ax(ax, "Cooling Load Distribution", "Cooling Load (Y2)", "Count")
        sns.histplot(filtered_df["Y2"], bins=24, kde=True, color="#22C55E", ax=ax)
        st.pyplot(fig)

    st.subheader("Average Loads by Orientation")
    orientation_summary = (
        filtered_df.groupby("X6")[["Y1", "Y2"]]
        .mean()
        .reset_index()
        .melt(id_vars="X6", var_name="Load Type", value_name="Average Load")
    )
    orientation_summary["X6"] = orientation_summary["X6"].astype(str)
    orientation_summary["Load Type"] = orientation_summary["Load Type"].map({"Y1": "Heating Load", "Y2": "Cooling Load"})

    fig, ax = plt.subplots(figsize=(10, 4.8))
    _style_fig(fig)
    _style_ax(ax, "Average Heating and Cooling Load by Orientation", "Orientation (X6)", "Average Load")
    sns.barplot(
        data=orientation_summary,
        x="X6",
        y="Average Load",
        hue="Load Type",
        palette=["#38BDF8", "#22C55E"],
        ax=ax,
    )
    ax.legend(title="Load Type", facecolor="#0F172A", edgecolor="#38BDF8", labelcolor="white")
    st.pyplot(fig)


def show_charts_page(filtered_df: pd.DataFrame, selected_features):
    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
        return

    st.subheader("Select Charts to View")

    chart_options = st.multiselect(
        "",
        [
            "Scatter Plot",
            "Correlation Heatmap",
            "Box Plot",
            "Violin Plot",
            "Orientation Count Plot",
            "Bar Chart",
            "Line Chart",
            "Area Chart",
        ],
        default=["Scatter Plot", "Correlation Heatmap", "Box Plot"],
        key="chart_selector",
    )

    st.markdown("---")

    if "Scatter Plot" in chart_options:
        st.subheader("Scatter Plot Analysis")
        col1, col2 = st.columns(2)

        with col1:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            _style_fig(fig)
            _style_ax(ax, "Relative Compactness vs Heating Load", "Relative Compactness (X1)", "Heating Load (Y1)")
            plot_df = filtered_df.copy()
            plot_df["X8_str"] = plot_df["X8"].astype(str)
            sns.scatterplot(
                data=plot_df,
                x="X1",
                y="Y1",
                hue="X8_str",
                palette=PALETTE[: plot_df["X8_str"].nunique()],
                alpha=0.85,
                s=55,
                ax=ax,
            )
            ax.legend(title="Glazing Dist.", facecolor="#0F172A", edgecolor="#38BDF8", labelcolor="white")
            st.pyplot(fig)

        with col2:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            _style_fig(fig)
            _style_ax(ax, "Surface Area vs Cooling Load", "Surface Area (X2)", "Cooling Load (Y2)")
            plot_df = filtered_df.copy()
            plot_df["X6_str"] = plot_df["X6"].astype(str)
            sns.scatterplot(
                data=plot_df,
                x="X2",
                y="Y2",
                hue="X6_str",
                palette=PALETTE[: plot_df["X6_str"].nunique()],
                alpha=0.85,
                s=55,
                ax=ax,
            )
            ax.legend(title="Orientation", facecolor="#0F172A", edgecolor="#38BDF8", labelcolor="white")
            st.pyplot(fig)

    if "Correlation Heatmap" in chart_options:
        st.subheader("Correlation Heatmap")

        features = selected_features if selected_features else ["X1", "X2", "X3", "X4", "X5", "X6", "X7", "X8", "Y1", "Y2"]
        numeric_df = filtered_df[features].copy()

        fig, ax = plt.subplots(figsize=(10, 7))
        _style_fig(fig)
        ax.set_facecolor("#0F172A")
        sns.heatmap(
            numeric_df.corr(numeric_only=True),
            annot=True,
            fmt=".2f",
            cmap="coolwarm",
            center=0,
            linewidths=0.5,
            ax=ax,
        )
        ax.set_title("Correlation Matrix", color="white", fontsize=14, fontweight="bold", pad=12)
        st.pyplot(fig)

    if "Box Plot" in chart_options:
        st.subheader("Box Plot Comparison")
        col1, col2 = st.columns(2)

        with col1:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            _style_fig(fig)
            _style_ax(ax, "Heating Load by Orientation", "Orientation (X6)", "Heating Load (Y1)")
            sns.boxplot(
                data=filtered_df,
                x="X6",
                y="Y1",
                palette=PALETTE,
                ax=ax,
            )
            st.pyplot(fig)

        with col2:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            _style_fig(fig)
            _style_ax(ax, "Cooling Load by Orientation", "Orientation (X6)", "Cooling Load (Y2)")
            sns.boxplot(
                data=filtered_df,
                x="X6",
                y="Y2",
                palette=PALETTE,
                ax=ax,
            )
            st.pyplot(fig)

    if "Violin Plot" in chart_options:
        st.subheader("Violin Plot Comparison")
        col1, col2 = st.columns(2)

        with col1:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            _style_fig(fig)
            _style_ax(ax, "Heating Load by Glazing Distribution", "Glazing Dist. (X8)", "Heating Load (Y1)")
            sns.violinplot(
                data=filtered_df,
                x="X8",
                y="Y1",
                palette=PALETTE,
                inner="quartile",
                ax=ax,
            )
            st.pyplot(fig)

        with col2:
            fig, ax = plt.subplots(figsize=(6, 4.5))
            _style_fig(fig)
            _style_ax(ax, "Cooling Load by Glazing Distribution", "Glazing Dist. (X8)", "Cooling Load (Y2)")
            sns.violinplot(
                data=filtered_df,
                x="X8",
                y="Y2",
                palette=PALETTE,
                inner="quartile",
                ax=ax,
            )
            st.pyplot(fig)

    if "Orientation Count Plot" in chart_options:
        st.subheader("Orientation Count Plot")
        fig, ax = plt.subplots(figsize=(8, 4.5))
        _style_fig(fig)
        _style_ax(ax, "Orientation Frequency", "Orientation (X6)", "Count")
        sns.countplot(data=filtered_df, x="X6", palette=PALETTE, ax=ax)
        st.pyplot(fig)

    if "Bar Chart" in chart_options:
        st.subheader("Average Loads by Glazing Distribution")
        grouped = (
            filtered_df.groupby("X8")[["Y1", "Y2"]]
            .mean()
            .reset_index()
            .melt(id_vars="X8", var_name="Load Type", value_name="Average Load")
        )
        grouped["Load Type"] = grouped["Load Type"].map({"Y1": "Heating Load", "Y2": "Cooling Load"})

        fig, ax = plt.subplots(figsize=(10, 4.8))
        _style_fig(fig)
        _style_ax(ax, "Average Heating and Cooling Load by Glazing Distribution", "Glazing Dist. (X8)", "Average Load")
        sns.barplot(
            data=grouped,
            x="X8",
            y="Average Load",
            hue="Load Type",
            palette=["#38BDF8", "#22C55E"],
            ax=ax,
        )
        ax.legend(title="Load Type", facecolor="#0F172A", edgecolor="#38BDF8", labelcolor="white")
        st.pyplot(fig)

    if "Line Chart" in chart_options:
        st.subheader("Line Chart")
        sorted_df = filtered_df.sort_values("X1").reset_index(drop=True)

        fig, ax = plt.subplots(figsize=(10, 4.8))
        _style_fig(fig)
        _style_ax(ax, "Trend of Heating and Cooling Load by Relative Compactness", "Sorted Record Index", "Load")
        ax.plot(sorted_df.index, sorted_df["Y1"], label="Heating Load", color="#38BDF8", linewidth=2.2)
        ax.plot(sorted_df.index, sorted_df["Y2"], label="Cooling Load", color="#22C55E", linewidth=2.2)
        ax.legend(facecolor="#0F172A", edgecolor="#38BDF8", labelcolor="white")
        st.pyplot(fig)

    if "Area Chart" in chart_options:
        st.subheader("Area Chart")
        sorted_df = filtered_df.sort_values("X1").reset_index(drop=True)
        sorted_df["cum_heating"] = sorted_df["Y1"].cumsum()
        sorted_df["cum_cooling"] = sorted_df["Y2"].cumsum()

        fig, ax = plt.subplots(figsize=(10, 4.8))
        _style_fig(fig)
        _style_ax(ax, "Cumulative Heating and Cooling Load", "Sorted Record Index", "Cumulative Load")
        ax.fill_between(sorted_df.index, sorted_df["cum_heating"], color="#38BDF8", alpha=0.30, label="Cumulative Heating")
        ax.fill_between(sorted_df.index, sorted_df["cum_cooling"], color="#22C55E", alpha=0.25, label="Cumulative Cooling")
        ax.legend(facecolor="#0F172A", edgecolor="#38BDF8", labelcolor="white")
        st.pyplot(fig)


def show_dataset_explorer(filtered_df: pd.DataFrame, selected_features):
    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
        return

    st.markdown("## Dataset Explorer")
    st.caption("Scrollable preview of the filtered dataset.")

    st.markdown("---")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Rows", len(filtered_df))
    with col2:
        st.metric("Columns", len(filtered_df.columns))
    with col3:
        st.metric("Features Selected", len(selected_features))
    with col4:
        st.metric("Avg Heating Load", round(filtered_df["Y1"].mean(), 2))

    st.markdown("---")
    st.subheader("Filtered Dataset Preview")
    st.dataframe(filtered_df, use_container_width=True, height=650)