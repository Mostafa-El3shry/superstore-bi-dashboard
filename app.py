"""
Assignment 3 - Executive BI Dashboard
Business Intelligence & Data Mining (BIDM) - Section 5

Interactive Streamlit + Plotly dashboard over the Sample Superstore
retail dataset (9,994 orders, 2017-2020).

Run locally:
    pip install -r requirements.txt
    streamlit run app.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Superstore Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path(__file__).parent / "data" / "superstore.csv"


# ---------------------------------------------------------------------------
# Data loading (cached) - relative path only, no hardcoded local paths
# ---------------------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    """Load the Superstore dataset and parse the date columns."""
    df = pd.read_csv(path)
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    return df


df = load_data(str(DATA_PATH))

# ---------------------------------------------------------------------------
# Sidebar filters (4 filters: Region, Category, Segment, Date range)
# ---------------------------------------------------------------------------
st.sidebar.header("🔎 Filters")
st.sidebar.caption("Slice the data cube: every chart and KPI updates live.")

regions = st.sidebar.multiselect(
    "Region", options=sorted(df["Region"].unique()), default=sorted(df["Region"].unique())
)
categories = st.sidebar.multiselect(
    "Category", options=sorted(df["Category"].unique()), default=sorted(df["Category"].unique())
)
segments = st.sidebar.multiselect(
    "Segment", options=sorted(df["Segment"].unique()), default=sorted(df["Segment"].unique())
)

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()
date_range = st.sidebar.date_input(
    "Order Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)

# ---------------------------------------------------------------------------
# Filter application + empty-state handling
# ---------------------------------------------------------------------------
def apply_filters(data: pd.DataFrame) -> pd.DataFrame:
    """Return the rows matching every sidebar filter."""
    mask = (
        data["Region"].isin(regions)
        & data["Category"].isin(categories)
        & data["Segment"].isin(segments)
    )
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        mask &= data["Order Date"].between(start, end)
    return data[mask]


fdf = apply_filters(df)

if fdf.empty:
    st.warning(
        "⚠️ No rows match the current filters. "
        "Widen the date range or re-select at least one Region, Category and Segment."
    )
    st.stop()

# ---------------------------------------------------------------------------
# KPI calculations (current selection vs. the previous equal-length period)
# ---------------------------------------------------------------------------
def previous_period(data: pd.DataFrame) -> pd.DataFrame:
    """Rows from the period of the same length immediately before the selection."""
    if not (isinstance(date_range, (tuple, list)) and len(date_range) == 2):
        return data.iloc[0:0]
    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    span = end - start
    prev_end = start - pd.Timedelta(days=1)
    prev_start = prev_end - span
    base = df[  # compare inside the same Region/Category/Segment slice
        df["Region"].isin(regions)
        & df["Category"].isin(categories)
        & df["Segment"].isin(segments)
    ]
    return base[base["Order Date"].between(prev_start, prev_end)]


def kpis(data: pd.DataFrame) -> dict:
    """Headline metrics for a slice of orders."""
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    orders = data["Order ID"].nunique()
    return {
        "sales": sales,
        "profit": profit,
        "margin": (profit / sales * 100) if sales else 0.0,
        "orders": orders,
        "aov": (sales / orders) if orders else 0.0,
    }


cur = kpis(fdf)
prev = kpis(previous_period(fdf))


def delta(cur_val: float, prev_val: float, pct: bool = True) -> str | None:
    """Delta string for st.metric, or None when there is no previous period."""
    if prev_val == 0:
        return None
    change = cur_val - prev_val
    return f"{change / abs(prev_val) * 100:+.1f}%" if pct else f"{change:+,.0f}"


# ---------------------------------------------------------------------------
# Header + KPI cards
# ---------------------------------------------------------------------------
st.title("📊 Superstore Executive BI Dashboard")
st.caption(
    f"{len(fdf):,} order lines • {fdf['Order Date'].min():%d %b %Y} → "
    f"{fdf['Order Date'].max():%d %b %Y} • deltas vs. the previous equal-length period"
)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("💰 Total Sales", f"${cur['sales']:,.0f}", delta(cur["sales"], prev["sales"]))
c2.metric("📈 Total Profit", f"${cur['profit']:,.0f}", delta(cur["profit"], prev["profit"]))
c3.metric("🎯 Profit Margin", f"{cur['margin']:.1f}%", delta(cur["margin"], prev["margin"]))
c4.metric("🧾 Orders", f"{cur['orders']:,}", delta(cur["orders"], prev["orders"]))
c5.metric("🛒 Avg Order Value", f"${cur['aov']:,.0f}", delta(cur["aov"], prev["aov"]))

st.divider()

# ---------------------------------------------------------------------------
# Chart 1 - Trend: monthly Sales (bars) + Profit Margin % (line, 2nd axis)
# ---------------------------------------------------------------------------
def trend_chart(data: pd.DataFrame) -> go.Figure:
    monthly = (
        data.set_index("Order Date")
        .resample("ME")
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
    )
    monthly["Margin %"] = np.where(monthly["Sales"] != 0, monthly["Profit"] / monthly["Sales"] * 100, 0)
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(x=monthly["Order Date"], y=monthly["Sales"], name="Sales", marker_color="#1f77b4"),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=monthly["Order Date"], y=monthly["Margin %"], name="Profit Margin %",
            mode="lines+markers", line=dict(color="#ff7f0e", width=3),
        ),
        secondary_y=True,
    )
    fig.update_layout(title="Monthly Revenue Trend & Profit Margin", hovermode="x unified", height=420)
    fig.update_yaxes(title_text="Sales ($)", secondary_y=False)
    fig.update_yaxes(title_text="Margin (%)", secondary_y=True)
    return fig


st.plotly_chart(trend_chart(fdf), use_container_width=True)

# ---------------------------------------------------------------------------
# Chart 2 - Comparison: sub-categories ranked by Sales, colored by margin
# ---------------------------------------------------------------------------
def comparison_chart(data: pd.DataFrame) -> go.Figure:
    grouped = (
        data.groupby("Sub-Category", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )
    grouped["Margin %"] = np.where(grouped["Sales"] != 0, grouped["Profit"] / grouped["Sales"] * 100, 0)
    grouped = grouped.sort_values("Sales")
    fig = px.bar(
        grouped, x="Sales", y="Sub-Category", orientation="h", color="Margin %",
        color_continuous_scale="RdYlGn", title="Sub-Category Ranking: Sales vs. Margin",
        labels={"Sales": "Sales ($)"}, height=520,
    )
    fig.update_layout(coloraxis_colorbar_title="Margin %")
    return fig


# ---------------------------------------------------------------------------
# Chart 3 - Relationship: Discount vs. Profit bubble scatter + OLS trendline
# ---------------------------------------------------------------------------
def relationship_chart(data: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        data, x="Discount", y="Profit", size="Sales", color="Category",
        trendline="ols", hover_name="Product Name",
        title="Discount vs. Profit (bubble = Sales, OLS trendline per category)",
        labels={"Profit": "Profit ($)", "Discount": "Discount"}, height=520,
    )
    return fig


left, right = st.columns(2)
left.plotly_chart(comparison_chart(fdf), use_container_width=True)
right.plotly_chart(relationship_chart(fdf), use_container_width=True)

# ---------------------------------------------------------------------------
# Chart 4 - Drill-down donut: Channel (Segment) mix inside the selection
# ---------------------------------------------------------------------------
def donut_chart(data: pd.DataFrame) -> go.Figure:
    mix = data.groupby("Segment", as_index=False)["Sales"].sum()
    fig = px.pie(
        mix, names="Segment", values="Sales", hole=0.55,
        title="Sales Mix by Customer Segment", height=420,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig


st.plotly_chart(donut_chart(fdf), use_container_width=True)

# ---------------------------------------------------------------------------
# Automated insight callout (generated from the filtered data)
# ---------------------------------------------------------------------------
def auto_insights(data: pd.DataFrame) -> tuple[str, str | None]:
    """One headline insight and, when relevant, one risk warning."""
    by_region = data.groupby("Region")["Sales"].sum().sort_values(ascending=False)
    by_cat = data.groupby("Category").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    by_cat["Margin %"] = np.where(by_cat["Sales"] != 0, by_cat["Profit"] / by_cat["Sales"] * 100, 0)
    best_cat = by_cat["Margin %"].idxmax()
    top_region = by_region.index[0]
    top_share = by_region.iloc[0] / by_region.sum() * 100

    insight = (
        f"💡 {top_region} leads this selection with {top_share:.0f}% of sales, and "
        f"{best_cat} is the healthiest category at {by_cat.loc[best_cat, 'Margin %']:.1f}% margin."
    )

    loss = data.groupby("Sub-Category")["Profit"].sum().sort_values()
    warning = None
    if loss.iloc[0] < 0:
        warning = (
            f"⚠️ {loss.index[0]} is losing money in this selection "
            f"(${loss.iloc[0]:,.0f} net). Review its discounting before the next promo."
        )
    return insight, warning


insight, warning = auto_insights(fdf)
st.success(insight)
if warning:
    st.info(warning)

# ---------------------------------------------------------------------------
# Filtered data download + preview
# ---------------------------------------------------------------------------
st.divider()
st.download_button(
    label="⬇️ Download filtered data as CSV",
    data=fdf.to_csv(index=False).encode("utf-8"),
    file_name="superstore_filtered.csv",
    mime="text/csv",
)

with st.expander("Preview the filtered rows"):
    st.dataframe(fdf.head(100), use_container_width=True)
