from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Hotel Booking & Revenue Intelligence",
    page_icon="🏨",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "hotel_bookings.csv"
MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTH_MAP = {month: number for number, month in enumerate(MONTHS, start=1)}
LEAD_BANDS = ["0–7 days", "8–30 days", "31–90 days", "91–180 days", "181+ days"]


@st.cache_data(show_spinner="Loading and preparing hotel booking data...")
def load_and_prepare(csv_path: str):
    raw = pd.read_csv(csv_path)
    quality = {
        "original_rows": int(len(raw)),
        "duplicate_rows_removed": int(raw.duplicated().sum()),
    }

    data = raw.drop_duplicates().copy()
    data["children"] = data["children"].fillna(0)
    data["total_guests"] = data["adults"] + data["children"] + data["babies"]
    quality["zero_guest_rows_removed"] = int((data["total_guests"] == 0).sum())
    data = data.loc[data["total_guests"] > 0].copy()

    data["arrival_month_num"] = data["arrival_date_month"].map(MONTH_MAP)
    data["total_nights"] = data["stays_in_weekend_nights"] + data["stays_in_week_nights"]
    data["lead_time_band"] = pd.cut(
        data["lead_time"],
        bins=[-1, 7, 30, 90, 180, np.inf],
        labels=LEAD_BANDS,
    )

    # Use the dataset's explicit reservation status to identify completed stays.
    data["completed_stay"] = data["reservation_status"].eq("Check-Out")
    revenue_mask = (
        data["completed_stay"]
        & (data["total_nights"] > 0)
        & (data["adr"] >= 0)
    )
    data["estimated_room_revenue"] = 0.0
    data.loc[revenue_mask, "estimated_room_revenue"] = (
        data.loc[revenue_mask, "adr"] * data.loc[revenue_mask, "total_nights"]
    )

    quality["clean_rows"] = int(len(data))
    quality["completed_stays"] = int(data["completed_stay"].sum())
    return data, quality


st.title("Hotel Booking & Revenue Intelligence")
st.caption(
    "A business analytics project exploring booking cancellation/no-show outcomes, "
    "completed stays and estimated room revenue."
)

if not DATA_PATH.exists():
    st.error("hotel_bookings.csv was not found. Upload it to the same repository folder as app.py.")
    st.stop()

try:
    df, quality = load_and_prepare(str(DATA_PATH))
except Exception as exc:
    st.error(f"The dataset could not be loaded: {exc}")
    st.stop()

with st.sidebar:
    st.header("Dashboard filters")
    available_years = sorted(df["arrival_date_year"].dropna().astype(int).unique().tolist())
    default_year_index = available_years.index(2016) if 2016 in available_years else 0
    selected_year = st.selectbox("Arrival year", available_years, index=default_year_index)

    hotel_options = sorted(df["hotel"].dropna().unique().tolist())
    selected_hotels = st.multiselect("Hotel type", hotel_options, default=hotel_options)

    segment_options = sorted(df["market_segment"].dropna().unique().tolist())
    selected_segments = st.multiselect("Market segment", segment_options, default=segment_options)

    st.markdown("---")
    st.caption("The monthly comparison defaults to 2016, the only complete calendar year in this dataset.")

filtered = df[
    (df["arrival_date_year"] == selected_year)
    & df["hotel"].isin(selected_hotels)
    & df["market_segment"].isin(selected_segments)
].copy()

if filtered.empty:
    st.warning("No records match these filters. Select at least one hotel and one market segment.")
    st.stop()

booking_count = int(len(filtered))
cancel_no_show_rate = float(filtered["is_canceled"].mean() * 100)
completed_stays = int(filtered["completed_stay"].sum())
estimated_revenue = float(filtered["estimated_room_revenue"].sum())

k1, k2, k3, k4 = st.columns(4)
k1.metric("Bookings in selected year", f"{booking_count:,.0f}")
k2.metric("Cancellation / no-show rate", f"{cancel_no_show_rate:.1f}%")
k3.metric("Completed stays", f"{completed_stays:,.0f}")
k4.metric("Estimated room revenue", f"{estimated_revenue:,.0f}")
st.caption(
    "The dataset's is_canceled flag marks both Canceled and No-Show records as 1. "
    "The rate above therefore represents cancellation/no-show outcomes. "
    "Estimated room revenue = ADR × nights for Check-Out stays with positive nights and non-negative ADR; it is not profit or audited revenue."
)

if selected_year != 2016:
    st.warning(
        "2016 is the only complete calendar year in this dataset. "
        "2015 and 2017 contain partial-year arrival records, so monthly comparisons for those years are incomplete."
    )

st.divider()
st.header("Business question 1: What factors are associated with cancellation/no-show outcomes?")

left, right = st.columns(2)
with left:
    hotel_rates = (
        filtered.groupby("hotel", as_index=False)
        .agg(bookings=("is_canceled", "size"), outcome_rate=("is_canceled", "mean"))
    )
    hotel_rates["outcome_rate"] *= 100
    fig = px.bar(
        hotel_rates,
        x="hotel",
        y="outcome_rate",
        text=hotel_rates["outcome_rate"].map(lambda value: f"{value:.1f}%"),
        hover_data={"bookings": True, "outcome_rate": ":.1f"},
        title="Cancellation / No-Show Rate by Hotel Type",
        labels={"hotel": "Hotel type", "outcome_rate": "Rate (%)"},
    )
    fig.update_layout(yaxis_range=[0, max(10, hotel_rates["outcome_rate"].max() * 1.2)])
    st.plotly_chart(fig, use_container_width=True)

with right:
    lead_rates = (
        filtered.groupby("lead_time_band", observed=False, as_index=False)
        .agg(bookings=("is_canceled", "size"), outcome_rate=("is_canceled", "mean"))
    )
    lead_rates["outcome_rate"] *= 100
    lead_rates["lead_time_band"] = pd.Categorical(
        lead_rates["lead_time_band"], categories=LEAD_BANDS, ordered=True
    )
    lead_rates = lead_rates.sort_values("lead_time_band")
    fig = px.bar(
        lead_rates,
        x="lead_time_band",
        y="outcome_rate",
        text=lead_rates["outcome_rate"].map(lambda value: f"{value:.1f}%"),
        hover_data={"bookings": True, "outcome_rate": ":.1f"},
        title="Cancellation / No-Show Rate by Booking Lead Time",
        labels={"lead_time_band": "Days between booking and arrival", "outcome_rate": "Rate (%)"},
    )
    st.plotly_chart(fig, use_container_width=True)

segment_rates = (
    filtered.loc[filtered["market_segment"] != "Undefined"]
    .groupby("market_segment", as_index=False)
    .agg(bookings=("is_canceled", "size"), outcome_rate=("is_canceled", "mean"))
)
segment_rates["outcome_rate"] *= 100
segment_rates = segment_rates.sort_values("outcome_rate", ascending=False)
fig = px.bar(
    segment_rates,
    x="outcome_rate",
    y="market_segment",
    orientation="h",
    text=segment_rates["outcome_rate"].map(lambda value: f"{value:.1f}%"),
    hover_data={"bookings": True, "outcome_rate": ":.1f"},
    title="Cancellation / No-Show Rate by Market Segment",
    labels={"market_segment": "Market segment", "outcome_rate": "Rate (%)"},
)
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, use_container_width=True)
st.caption("The two records labelled 'Undefined' are excluded from the market-segment chart. Interpret rates from small segments cautiously.")

st.divider()
st.header("Business question 2: How do completed stays and estimated room revenue vary by month and hotel type?")

completed = filtered.loc[filtered["completed_stay"]].copy()
monthly_stays = (
    completed.groupby("arrival_month_num")
    .size()
    .reindex(range(1, 13), fill_value=0)
    .rename("completed_stays")
    .reset_index()
)
monthly_stays["month"] = monthly_stays["arrival_month_num"].map(lambda number: MONTHS[number - 1])
fig = px.line(
    monthly_stays,
    x="month",
    y="completed_stays",
    markers=True,
    title=f"Completed Hotel Stays by Arrival Month ({selected_year})",
    labels={"month": "Arrival month", "completed_stays": "Completed stays"},
)
fig.update_yaxes(rangemode="tozero")
st.plotly_chart(fig, use_container_width=True)

monthly_revenue = (
    filtered.groupby("arrival_month_num", as_index=False)
    .agg(estimated_revenue=("estimated_room_revenue", "sum"))
)
monthly_revenue = monthly_revenue.set_index("arrival_month_num").reindex(range(1, 13), fill_value=0).reset_index()
monthly_revenue["month"] = monthly_revenue["arrival_month_num"].map(lambda number: MONTHS[number - 1])
fig = px.line(
    monthly_revenue,
    x="month",
    y="estimated_revenue",
    markers=True,
    title=f"Estimated Room Revenue by Arrival Month ({selected_year})",
    labels={"month": "Arrival month", "estimated_revenue": "Estimated room revenue (dataset units)"},
)
fig.update_yaxes(rangemode="tozero")
st.plotly_chart(fig, use_container_width=True)

revenue_hotel = (
    filtered.groupby("hotel", as_index=False)
    .agg(estimated_revenue=("estimated_room_revenue", "sum"))
)
fig = px.bar(
    revenue_hotel,
    x="hotel",
    y="estimated_revenue",
    text=revenue_hotel["estimated_revenue"].map(lambda value: f"{value:,.0f}"),
    title=f"Estimated Room Revenue by Hotel Type ({selected_year})",
    labels={"hotel": "Hotel type", "estimated_revenue": "Estimated room revenue (dataset units)"},
)
fig.update_yaxes(rangemode="tozero")
st.plotly_chart(fig, use_container_width=True)

with st.expander("Key observations and data limitations"):
    max_stay_row = monthly_stays.loc[monthly_stays["completed_stays"].idxmax()]
    max_revenue_row = monthly_revenue.loc[monthly_revenue["estimated_revenue"].idxmax()]
    st.markdown(
        f"- In {selected_year}, the highest number of completed stays occurred in **{max_stay_row['month']}** "
        f"({int(max_stay_row['completed_stays']):,} stays)."
    )
    st.markdown(
        f"- The highest estimated room revenue occurred in **{max_revenue_row['month']}** "
        f"({max_revenue_row['estimated_revenue']:,.2f} dataset units)."
    )
    st.markdown("- The data covers arrivals in 2015–2017; it should not be presented as a description of today's hotel market.")
    st.markdown("- The analysis is descriptive and observational. Associations do not establish cause and effect.")
    st.markdown("- `is_canceled` includes both Canceled and No-Show outcomes in this dataset.")
    st.markdown("- Estimated room revenue is ADR multiplied by total nights for Check-Out stays; the dataset does not provide audited revenue or profit.")
    st.markdown(f"- Original rows: {quality['original_rows']:,}; exact duplicates removed: {quality['duplicate_rows_removed']:,}; zero-guest rows removed: {quality['zero_guest_rows_removed']:,}; rows retained: {quality['clean_rows']:,}.")

st.caption("Dataset: Hotel Booking Demand (Kaggle) | Built with Python, Pandas, Plotly and Streamlit")
