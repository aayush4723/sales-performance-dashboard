"""Interactive Streamlit Web Dashboard for Retail Sales Performance Analytics."""

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics.metrics import (
    compute_category_performance,
    compute_customer_insights,
    compute_executive_kpis,
    compute_monthly_trends,
    compute_product_performance,
    compute_regional_performance,
)

st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).resolve().parent / "data" / "processed" / "retail_sales_cleaned.csv"


@st.cache_data
def load_cleaned_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date", "ship_date"])
    return df


def main() -> None:
    st.title("Retail Sales Performance Dashboard")
    st.caption(
        "End-to-End Analytics Pipeline (Python ETL | Oracle SQL Schema | Power BI | Streamlit)"
    )

    if not DATA_PATH.exists():
        st.error(f"Cleaned dataset not found at `{DATA_PATH}`. Run `python -m src.main` first.")
        st.stop()

    df = load_cleaned_data(DATA_PATH)

    # -------------------------------------------------------------------------
    # Sidebar Filters (Slicers)
    # -------------------------------------------------------------------------
    st.sidebar.header("Dashboard Filters")
    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    date_range = st.sidebar.date_input(
        "Order Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    regions = sorted(df["region"].unique())
    selected_regions = st.sidebar.multiselect("Region", regions, default=regions)

    categories = sorted(df["category"].unique())
    selected_categories = st.sidebar.multiselect("Category", categories, default=categories)

    segments = sorted(df["segment"].unique())
    selected_segments = st.sidebar.multiselect("Customer Segment", segments, default=segments)

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_dt, end_dt = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    else:
        start_dt, end_dt = pd.to_datetime(min_date), pd.to_datetime(max_date)

    filtered = df[
        (df["order_date"] >= start_dt)
        & (df["order_date"] <= end_dt)
        & (df["region"].isin(selected_regions))
        & (df["category"].isin(selected_categories))
        & (df["segment"].isin(selected_segments))
    ].copy()

    if filtered.empty:
        st.warning("No records match the current filter selection. Adjust sidebar filters.")
        st.stop()

    # -------------------------------------------------------------------------
    # Executive KPI Cards
    # -------------------------------------------------------------------------
    kpis = compute_executive_kpis(filtered)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Revenue", f"${kpis['total_revenue']:,.2f}")
    c2.metric("Total Profit", f"${kpis['total_profit']:,.2f}")
    c3.metric("Profit Margin", f"{kpis['profit_margin_pct']:.2f}%")
    c4.metric("Total Orders", f"{kpis['total_orders']:,}")
    c5.metric("Avg Order Value", f"${kpis['average_order_value']:,.2f}")

    st.divider()

    # -------------------------------------------------------------------------
    # Analytical Tabs
    # -------------------------------------------------------------------------
    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Executive Overview",
            "Regional & Category Deep Dive",
            "Product & Customer Insights",
            "Data Explorer",
        ]
    )

    monthly = compute_monthly_trends(filtered)
    reg_df, top_cities = compute_regional_performance(filtered)
    cat_df, subcat_df = compute_category_performance(filtered)
    top_products, declining_products = compute_product_performance(filtered, top_n=10)
    seg_df, top_customers = compute_customer_insights(filtered, top_n=10)

    with tab1:
        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=monthly["order_year_month"],
                y=monthly["revenue"],
                mode="lines+markers",
                name="Net Revenue ($)",
                line=dict(color="#1F4E78", width=2.5),
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=monthly["order_year_month"],
                y=monthly["profit"],
                mode="lines+markers",
                name="Profit ($)",
                line=dict(color="#2E8B57", width=2),
            )
        )
        fig_trend.update_layout(
            title="Monthly Net Revenue & Profit Trend",
            xaxis_title="Month",
            yaxis_title="USD ($)",
            hovermode="x unified",
            height=380,
        )
        st.plotly_chart(fig_trend, width="stretch")

        col_l, col_r = st.columns(2)
        with col_l:
            fig_reg = px.bar(
                reg_df.sort_values("revenue"),
                x="revenue",
                y="region",
                orientation="h",
                text_auto="$.2s",
                color="profit_margin_pct",
                color_continuous_scale="Blues",
                title="Revenue & Margin by Region",
            )
            fig_reg.update_layout(height=360, yaxis_title="", xaxis_title="Net Revenue ($)")
            st.plotly_chart(fig_reg, width="stretch")

        with col_r:
            fig_cat = px.pie(
                cat_df,
                names="category",
                values="revenue",
                hole=0.45,
                title="Revenue Share by Category",
                color_discrete_sequence=["#1F4E78", "#2E75B6", "#ED7D31"],
            )
            fig_cat.update_layout(height=360)
            st.plotly_chart(fig_cat, width="stretch")

    with tab2:
        col_a, col_b = st.columns(2)
        with col_a:
            sub_sorted = subcat_df.sort_values("profit")
            sub_sorted["Status"] = sub_sorted["profit"].apply(
                lambda x: "Loss-Making" if x < 0 else "Profitable"
            )
            fig_sub = px.bar(
                sub_sorted,
                x="profit",
                y="sub_category",
                orientation="h",
                color="Status",
                color_discrete_map={"Profitable": "#2E8B57", "Loss-Making": "#C0392B"},
                title="Profit by Sub-Category",
            )
            fig_sub.update_layout(height=480, yaxis_title="", xaxis_title="Total Profit ($)")
            st.plotly_chart(fig_sub, width="stretch")

        with col_b:
            disc_df = filtered.copy()
            disc_df["discount_band"] = pd.cut(
                disc_df["discount"],
                bins=[-0.01, 0.0, 0.15, 0.30, 0.50, 1.0],
                labels=["0%", "1-15%", "16-30%", "31-50%", ">50%"],
            )
            band_summary = (
                disc_df.groupby("discount_band", observed=False)["profit_margin_pct"]
                .mean()
                .reset_index()
            )
            band_summary["Status"] = band_summary["profit_margin_pct"].apply(
                lambda x: "Negative" if x < 0 else "Positive"
            )
            fig_disc = px.bar(
                band_summary,
                x="discount_band",
                y="profit_margin_pct",
                color="Status",
                color_discrete_map={"Positive": "#2E8B57", "Negative": "#C0392B"},
                title="Mean Profit Margin (%) by Discount Band",
            )
            fig_disc.update_layout(height=480, xaxis_title="Discount Band", yaxis_title="Mean Margin (%)")
            st.plotly_chart(fig_disc, width="stretch")

        st.subheader("Top 15 Cities by Revenue")
        st.dataframe(top_cities, width="stretch", hide_index=True)

    with tab3:
        col_p1, col_p2 = st.columns(2)
        with col_p1:
            tp = top_products.sort_values("revenue").copy()
            tp["short_name"] = tp["product_name"].str.slice(0, 38)
            fig_tp = px.bar(
                tp,
                x="revenue",
                y="short_name",
                orientation="h",
                color="category",
                title="Top 10 Products by Net Revenue",
            )
            fig_tp.update_layout(height=420, yaxis_title="", xaxis_title="Net Revenue ($)")
            st.plotly_chart(fig_tp, width="stretch")

        with col_p2:
            fig_seg = px.bar(
                seg_df,
                x="segment",
                y=["revenue", "profit"],
                barmode="group",
                title="Revenue & Profit by Customer Segment",
                color_discrete_sequence=["#1F4E78", "#2E8B57"],
            )
            fig_seg.update_layout(height=420, xaxis_title="Segment", yaxis_title="USD ($)")
            st.plotly_chart(fig_seg, width="stretch")

        col_t1, col_t2 = st.columns(2)
        with col_t1:
            st.subheader("Top 10 Customers (Pareto)")
            st.dataframe(top_customers, width="stretch", hide_index=True)
        with col_t2:
            st.subheader("Declining Products (Latest vs Prior Year)")
            if declining_products.empty:
                st.info("Select at least 2 years in the Date Range filter to view YoY declining products.")
            else:
                st.dataframe(declining_products, width="stretch", hide_index=True)

    with tab4:
        st.subheader(f"Filtered Transactions ({len(filtered):,} rows)")
        display_cols = [
            "order_id",
            "order_date",
            "region",
            "state",
            "city",
            "segment",
            "category",
            "sub_category",
            "product_name",
            "quantity",
            "discount",
            "sales",
            "profit",
            "profit_margin_pct",
        ]
        st.dataframe(filtered[display_cols].head(500), width="stretch", hide_index=True)
        csv_bytes = filtered[display_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Filtered Data (CSV)",
            data=csv_bytes,
            file_name="filtered_sales_performance.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
