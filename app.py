
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from datetime import datetime

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Airbnb Pro | Analytics",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 2. PROFESSIONAL LIGHT THEME
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #172C43;
    --teal: #159B91;
    --light: #F4F7FA;
    --muted: #718096;
    --border: #E3EAF0;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background: #F4F7FA;
    color: #172C43;
}

[data-testid="stHeader"] {
    background: rgba(244,247,250,0.95);
}

.block-container {
    max-width: 1550px;
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E3EAF0;
}

[data-testid="stSidebar"] * {
    color: #263D53;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2 {
    color: #172C43;
    font-weight: 800;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #718096;
}

/* Sidebar navigation radio buttons */

[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 7px;
}

[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: #F5F8FA;
    border: 1px solid #E7EDF2;
    padding: 11px 13px;
    border-radius: 10px;
    transition: 0.2s;
}

[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: #E8F5F3;
    border-color: #159B91;
}

[data-testid="stSidebar"] div[role="radiogroup"] label p {
    font-weight: 600;
    color: #263D53 !important;
    font-size: 13px;
}

/* All input fields */

div[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border: 1px solid #DCE5EC !important;
    border-radius: 9px !important;
}

div[data-baseweb="select"] span,
div[data-baseweb="select"] input {
    color: #263D53 !important;
}

div[data-baseweb="popover"],
ul[role="listbox"] {
    background: #FFFFFF !important;
}

li[role="option"] {
    color: #263D53 !important;
}

input, textarea {
    color: #263D53 !important;
    background: #FFFFFF !important;
}

/* HERO */

.hero {
    position: relative;
    overflow: hidden;
    background:
        linear-gradient(105deg,
        rgba(17,43,65,0.94),
        rgba(15,115,111,0.85)),
        url("https://images.unsplash.com/photo-1511818966892-d7d671e672a2?auto=format&fit=crop&w=1800&q=85");
    background-size: cover;
    background-position: center;
    padding: 38px 38px;
    border-radius: 18px;
    margin-bottom: 25px;
    box-shadow: 0 8px 24px rgba(23,44,67,0.12);
}

.hero h1 {
    color: #FFFFFF !important;
    font-size: 34px !important;
    font-weight: 800 !important;
    margin: 0 0 10px 0;
}

.hero p {
    color: #E2F1F1 !important;
    font-size: 14px;
    margin: 0;
    line-height: 1.7;
}

.hero-tag {
    color: #B9F0E8;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 700;
    margin-bottom: 12px;
}

/* HEADINGS */

.page-heading {
    color: #172C43 !important;
    font-size: 26px !important;
    font-weight: 800 !important;
    margin-top: 8px;
    margin-bottom: 5px;
}

.page-description {
    color: #718096 !important;
    font-size: 13px !important;
    margin-bottom: 20px;
}

.section-heading {
    color: #203950 !important;
    font-size: 19px !important;
    font-weight: 750 !important;
    margin-top: 25px;
    margin-bottom: 5px;
}

.section-description {
    color: #718096 !important;
    font-size: 12px !important;
    margin-bottom: 15px;
}

/* KPI CARDS */

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E4EBF1;
    border-radius: 14px;
    padding: 20px 18px;
    min-height: 125px;
    box-shadow: 0 3px 12px rgba(20,45,65,0.04);
}

.kpi-label {
    color: #718096;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: .6px;
    text-transform: uppercase;
}

.kpi-value {
    color: #172C43;
    font-size: 27px;
    font-weight: 800;
    margin-top: 10px;
}

.kpi-note {
    color: #159B91;
    font-size: 11px;
    margin-top: 5px;
}

/* CHARTS */

[data-testid="stPlotlyChart"] {
    background: #FFFFFF;
    border: 1px solid #E5EBF0;
    border-radius: 14px;
    padding: 8px;
    box-shadow: 0 3px 12px rgba(20,45,65,0.035);
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button {
    background: #159B91 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    min-height: 40px;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #107C75 !important;
}

/* DATAFRAME */

[data-testid="stDataFrame"] {
    border: 1px solid #E3EAF0;
    border-radius: 12px;
    background: #FFFFFF;
}

/* DIVIDER */

hr {
    border-color: #E3EAF0 !important;
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. DATA LOADING
# ============================================================

@st.cache_data(show_spinner=False)
def load_local_csv(path, modified_time):
    return pd.read_csv(path, low_memory=False)


def clean_data(data):

    df = data.copy()

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    df = df.dropna(how="all")
    df = df.dropna(axis=1, how="all")

    rename_columns = {
        "name": "listing_name",
        "host_id": "host_id",
        "host_name": "host_name",
        "neighbourhood_group": "neighbourhood_group",
        "neighbourhood": "neighbourhood",
        "room_type": "room_type"
    }

    df.rename(columns=rename_columns, inplace=True)

    numeric_columns = [
        "id", "host_id", "lat", "long",
        "price", "service_fee",
        "minimum_nights", "number_of_reviews",
        "reviews_per_month", "review_rate_number",
        "availability_365",
        "calculated_host_listings_count",
        "construction_year"
    ]

    for col in numeric_columns:

        if col in df.columns:

            df[col] = pd.to_numeric(
                df[col].astype(str)
                .str.replace(r"[$, ]", "", regex=True)
                .replace(["nan", "None", ""], np.nan),
                errors="coerce"
            )

    text_columns = [
        "listing_name", "host_name",
        "neighbourhood", "neighbourhood_group",
        "room_type", "host_identity_verified",
        "instant_bookable", "cancellation_policy"
    ]

    for col in text_columns:

        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    if "last_review" in df.columns:
        df["last_review"] = pd.to_datetime(
            df["last_review"], errors="coerce"
        )

    df = df.drop_duplicates()

    return df


# ============================================================
# 4. SIDEBAR BRANDING AND DATA SOURCE
# ============================================================

st.sidebar.markdown("## 🏙️ AIRBNB PRO")
st.sidebar.caption("PROPERTY INTELLIGENCE PLATFORM")

st.sidebar.markdown("---")

uploaded_file = st.sidebar.file_uploader(
    "Upload Airbnb CSV",
    type=["csv"]
)

if st.sidebar.button("↻ Refresh Dataset", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

try:

    if uploaded_file is not None:

        raw_df = pd.read_csv(
            uploaded_file,
            low_memory=False
        )

        source_name = uploaded_file.name

    else:

        paths = [
            Path("../Datasets/Airbnb_Open_Data.csv"),
            Path("Datasets/Airbnb_Open_Data.csv"),
            Path("Airbnb_Open_Data.csv")
        ]

        dataset_path = next(
            (p for p in paths if p.exists()),
            None
        )

        if dataset_path is None:

            st.warning(
                "Please upload Airbnb_Open_Data.csv "
                "or place it inside your Datasets folder."
            )

            st.stop()

        raw_df = load_local_csv(
            str(dataset_path.resolve()),
            dataset_path.stat().st_mtime
        )

        source_name = dataset_path.name

    df = clean_data(raw_df)

except Exception as error:

    st.error(f"Dataset loading error: {error}")
    st.stop()


if df.empty:
    st.error("Your dataset contains no usable records.")
    st.stop()

if "price" not in df.columns:
    st.error("Price column is missing from the dataset.")
    st.stop()


# ============================================================
# 5. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown("---")
st.sidebar.markdown("### NAVIGATION")

pages = [
    "🏠 Executive Overview",
    "🗺️ Property Map",
    "💰 Pricing Analysis",
    "👤 Host Analytics",
    "⭐ Customer Insights",
    "📅 Availability Analysis",
    "📁 Dataset Explorer"
]

page = st.sidebar.radio(
    "Select Dashboard Section",
    pages,
    index=1,
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("### FILTER YOUR DATA")
st.sidebar.caption("Filters update the charts automatically.")


# ============================================================
# 6. GLOBAL FILTERS
# ============================================================

filtered = df.copy()

if "neighbourhood_group" in filtered.columns:

    location_options = sorted(
        filtered["neighbourhood_group"]
        .dropna().astype(str).unique()
    )

    selected_locations = st.sidebar.multiselect(
        "Neighbourhood Group",
        location_options,
        default=location_options
    )

    if selected_locations:

        filtered = filtered[
            filtered["neighbourhood_group"]
            .astype(str).isin(selected_locations)
        ]


if "neighbourhood" in filtered.columns:

    area_options = sorted(
        filtered["neighbourhood"]
        .dropna().astype(str).unique()
    )

    selected_areas = st.sidebar.multiselect(
        "Neighbourhood",
        area_options
    )

    if selected_areas:

        filtered = filtered[
            filtered["neighbourhood"]
            .astype(str).isin(selected_areas)
        ]


if "room_type" in filtered.columns:

    room_options = sorted(
        filtered["room_type"]
        .dropna().astype(str).unique()
    )

    selected_rooms = st.sidebar.multiselect(
        "Room Type",
        room_options,
        default=room_options
    )

    if selected_rooms:

        filtered = filtered[
            filtered["room_type"]
            .astype(str).isin(selected_rooms)
        ]


valid_prices = filtered["price"].dropna()

if not valid_prices.empty:

    minimum = max(0, int(valid_prices.min()))
    maximum = int(valid_prices.max())

    if minimum < maximum:

        selected_price = st.sidebar.slider(
            "Price Range ($)",
            minimum,
            maximum,
            (minimum, maximum)
        )

        filtered = filtered[
            filtered["price"].between(
                selected_price[0],
                selected_price[1]
            )
        ]


if "host_identity_verified" in filtered.columns:

    verify_options = sorted(
        filtered["host_identity_verified"]
        .dropna().astype(str).unique()
    )

    selected_verify = st.sidebar.multiselect(
        "Host Verification",
        verify_options,
        default=verify_options
    )

    if selected_verify:

        filtered = filtered[
            filtered["host_identity_verified"]
            .astype(str).isin(selected_verify)
        ]


if "instant_bookable" in filtered.columns:

    booking_options = sorted(
        filtered["instant_bookable"]
        .dropna().astype(str).unique()
    )

    selected_booking = st.sidebar.multiselect(
        "Instant Booking",
        booking_options,
        default=booking_options
    )

    if selected_booking:

        filtered = filtered[
            filtered["instant_bookable"]
            .astype(str).isin(selected_booking)
        ]


st.sidebar.markdown("---")
st.sidebar.caption(f"Source: {source_name}")
st.sidebar.caption(f"Records selected: {len(filtered):,}")


if filtered.empty:

    st.warning(
        "No listings match your selected filters. "
        "Please change the filters in the sidebar."
    )

    st.stop()


# ============================================================
# 7. CHART AND KPI HELPERS
# ============================================================

COLORS = [
    "#159B91",
    "#4285D4",
    "#9474C9",
    "#E8A44B",
    "#D8789B",
    "#4CA98D",
    "#6E9CCB",
    "#D36B5C"
]


def money(value):

    if pd.isna(value):
        return "$0"

    return f"${value:,.0f}"


def kpi(label, value, note="Based on selected listings"):

    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def heading(title, description):

    st.markdown(
        f'<div class="page-heading">{title}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="page-description">{description}</div>',
        unsafe_allow_html=True
    )


def section(title, description=""):

    st.markdown(
        f'<div class="section-heading">{title}</div>',
        unsafe_allow_html=True
    )

    if description:

        st.markdown(
            f'<div class="section-description">{description}</div>',
            unsafe_allow_html=True
        )


def style_chart(fig, height=400):

    fig.update_layout(
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Inter",
            color="#263D53",
            size=12
        ),
        title=dict(
            font=dict(
                size=17,
                color="#172C43"
            ),
            x=0.03
        ),
        margin=dict(
            l=25,
            r=20,
            t=65,
            b=35
        ),
        legend=dict(
            bgcolor="rgba(255,255,255,0)"
        ),
        xaxis=dict(
            gridcolor="#EDF1F5",
            zerolinecolor="#E1E8EF"
        ),
        yaxis=dict(
            gridcolor="#EDF1F5",
            zerolinecolor="#E1E8EF"
        )
    )

    return fig


def show_chart(fig, key):

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
        key=key
    )


def show_kpis():

    st.markdown(
        '<div class="section-heading">Executive Summary</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">A snapshot of the selected Airbnb listings and market indicators.</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        kpi("Total Listings", f"{len(filtered):,}")

    with c2:
        kpi("Average Price", money(filtered["price"].mean()))

    with c3:
        kpi(
            "Unique Hosts",
            f"{filtered['host_id'].nunique():,}"
            if "host_id" in filtered.columns else "N/A"
        )

    with c4:
        kpi(
            "Total Reviews",
            f"{filtered['number_of_reviews'].sum():,.0f}"
            if "number_of_reviews" in filtered.columns else "N/A"
        )

    with c5:
        kpi(
            "Average Availability",
            f"{filtered['availability_365'].mean():.0f} days"
            if "availability_365" in filtered.columns else "N/A"
        )


# ============================================================
# 8. MAIN HERO SECTION
# ============================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">AIRBNB DATA INTELLIGENCE</div>
    <h1>Explore Airbnb Properties</h1>
    <p>
        Discover property locations, compare rental prices,
        analyse host performance and understand customer behaviour.
        All insights update dynamically with your filters.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Dataset: {source_name}  |  "
    f"Showing {len(filtered):,} of {len(df):,} listings  |  "
    f"Updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)

show_kpis()


# ============================================================
# 9. EXECUTIVE OVERVIEW
# ============================================================

if page == "🏠 Executive Overview":

    heading(
        "Executive Overview",
        "Understand the Airbnb market through key metrics and visual analysis."
    )

    section(
        "Property Distribution",
        "Compare accommodation types and listing concentration across locations."
    )

    left, right = st.columns(2)

    with left:

        if "room_type" in filtered.columns:

            room_data = (
                filtered["room_type"]
                .value_counts()
                .reset_index()
            )

            room_data.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_data,
                names="Room Type",
                values="Listings",
                hole=0.55,
                color_discrete_sequence=COLORS,
                title="Listings by Room Type"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )

            show_chart(fig, "overview_room")

    with right:

        if "neighbourhood_group" in filtered.columns:

            location_data = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            location_data.columns = ["Location", "Listings"]

            fig = px.bar(
                location_data,
                x="Location",
                y="Listings",
                color="Listings",
                color_continuous_scale=["#BCE7DF", "#159B91"],
                title="Listings by Neighbourhood Group"
            )

            fig.update_layout(coloraxis_showscale=False)

            show_chart(fig, "overview_location")

    section(
        "Price and Stay Patterns",
        "Explore listing price distribution and minimum night requirements."
    )

    left, right = st.columns(2)

    with left:

        price_data = filtered.dropna(subset=["price"])

        if not price_data.empty:

            low = price_data["price"].quantile(0.01)
            high = price_data["price"].quantile(0.99)

            price_data = price_data[
                price_data["price"].between(low, high)
            ]

            fig = px.histogram(
                price_data,
                x="price",
                nbins=35,
                color_discrete_sequence=["#159B91"],
                title="Listing Price Distribution"
            )

            fig.update_layout(
                xaxis_title="Price ($)",
                yaxis_title="Number of Listings"
            )

            show_chart(fig, "overview_price")

    with right:

        if "minimum_nights" in filtered.columns:

            nights = filtered[
                filtered["minimum_nights"].between(1, 60)
            ]

            fig = px.histogram(
                nights,
                x="minimum_nights",
                nbins=30,
                color_discrete_sequence=["#9474C9"],
                title="Minimum Nights Distribution"
            )

            show_chart(fig, "overview_nights")


# ============================================================
# 10. PROPERTY MAP
# ============================================================

elif page == "🗺️ Property Map":

    heading(
        "Interactive Property Map",
        "Explore Airbnb listings geographically and compare property locations."
    )

    section(
        "Geographic Listing Explorer",
        "Each marker represents a property. Hover over the markers to inspect listing details."
    )

    if {"lat", "long"}.issubset(filtered.columns):

        map_df = filtered.dropna(
            subset=["lat", "long"]
        ).copy()

        map_df = map_df[
            map_df["lat"].between(-90, 90)
            & map_df["long"].between(-180, 180)
        ]

        map_limit = st.selectbox(
            "Number of map markers",
            [1000, 3000, 5000, 10000, 20000],
            index=2
        )

        if len(map_df) > map_limit:

            map_df = map_df.sample(
                map_limit,
                random_state=42
            )

        if not map_df.empty:

            hover_columns = [
                col for col in [
                    "listing_name",
                    "neighbourhood",
                    "neighbourhood_group",
                    "price",
                    "room_type",
                    "number_of_reviews"
                ]
                if col in map_df.columns
            ]

            fig = px.scatter_mapbox(
                map_df,
                lat="lat",
                lon="long",
                color=(
                    "room_type"
                    if "room_type" in map_df.columns else None
                ),
                hover_name=(
                    "listing_name"
                    if "listing_name" in map_df.columns else None
                ),
                hover_data=hover_columns,
                zoom=9,
                height=650,
                color_discrete_sequence=COLORS,
                title="Geographic Distribution of Airbnb Properties"
            )

            fig.update_layout(
                mapbox_style="open-street-map",
                mapbox=dict(
                    center=dict(
                        lat=map_df["lat"].median(),
                        lon=map_df["long"].median()
                    )
                ),
                paper_bgcolor="#FFFFFF",
                font_color="#263D53",
                margin=dict(l=0, r=0, t=60, b=0)
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                key="property_map"
            )

            st.caption(
                f"Displaying {len(map_df):,} valid property coordinates. "
                "The map may display fewer markers than the filtered dataset "
                "when the marker limit is applied."
            )

        else:

            st.warning("No valid latitude and longitude records found.")

    else:

        st.warning("Latitude and longitude columns are required.")

    section(
        "Location Comparison",
        "Compare listing counts and average prices across neighbourhood groups."
    )

    if "neighbourhood_group" in filtered.columns:

        location_summary = (
            filtered.groupby("neighbourhood_group")
            .agg(
                Total_Listings=("price", "size"),
                Average_Price=("price", "mean")
            )
            .reset_index()
            .sort_values("Total_Listings", ascending=False)
        )

        st.dataframe(
            location_summary,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 11. PRICING ANALYSIS
# ============================================================

elif page == "💰 Pricing Analysis":

    heading(
        "Pricing Analysis",
        "Explore rental pricing patterns across room types and locations."
    )

    section(
        "Price Comparison",
        "Understand how listing prices differ between accommodation categories."
    )

    left, right = st.columns(2)

    with left:

        if "room_type" in filtered.columns:

            box_data = filtered.dropna(
                subset=["price", "room_type"]
            )

            fig = px.box(
                box_data,
                x="room_type",
                y="price",
                color="room_type",
                color_discrete_sequence=COLORS,
                title="Price Distribution by Room Type"
            )

            show_chart(fig, "pricing_box")

    with right:

        if "neighbourhood_group" in filtered.columns:

            location_price = (
                filtered.groupby("neighbourhood_group")["price"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                location_price,
                x="neighbourhood_group",
                y="price",
                color="price",
                color_continuous_scale=["#BCE7DF", "#159B91"],
                title="Average Price by Location"
            )

            fig.update_layout(coloraxis_showscale=False)

            show_chart(fig, "pricing_location")

    section(
        "Pricing Relationships",
        "Explore the relationship between listing prices and service fees."
    )

    if "service_fee" in filtered.columns:

        scatter = filtered.dropna(
            subset=["price", "service_fee"]
        )

        if not scatter.empty:

            scatter = scatter.sample(
                min(4000, len(scatter)),
                random_state=42
            )

            fig = px.scatter(
                scatter,
                x="price",
                y="service_fee",
                color=(
                    "room_type"
                    if "room_type" in scatter.columns else None
                ),
                opacity=0.65,
                color_discrete_sequence=COLORS,
                title="Listing Price vs Service Fee"
            )

            show_chart(fig, "pricing_scatter")

    section("Pricing Summary")

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi("Minimum Price", money(filtered["price"].min()))

    with c2:
        kpi("Median Price", money(filtered["price"].median()))

    with c3:
        kpi("Maximum Price", money(filtered["price"].max()))


# ============================================================
# 12. HOST ANALYTICS
# ============================================================

elif page == "👤 Host Analytics":

    heading(
        "Host Analytics",
        "Understand host activity, verification and listing distribution."
    )

    if "host_id" in filtered.columns:

        section(
            "Top Performing Hosts",
            "Hosts ranked by their number of listings in the filtered dataset."
        )

        host_data = (
            filtered.groupby("host_id")
            .size()
            .reset_index(name="Listings")
            .nlargest(15, "Listings")
        )

        fig = px.bar(
            host_data,
            x="host_id",
            y="Listings",
            color="Listings",
            color_continuous_scale=["#BCE7DF", "#159B91"],
            title="Top 15 Hosts by Listing Count"
        )

        fig.update_layout(coloraxis_showscale=False)

        show_chart(fig, "host_top")

    left, right = st.columns(2)

    with left:

        if "host_identity_verified" in filtered.columns:

            verification = (
                filtered["host_identity_verified"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            verification.columns = ["Verification", "Listings"]

            fig = px.pie(
                verification,
                names="Verification",
                values="Listings",
                hole=0.55,
                color_discrete_sequence=COLORS,
                title="Host Verification Status"
            )

            show_chart(fig, "host_verification")

    with right:

        if "host_identity_verified" in filtered.columns:

            verified_price = (
                filtered.groupby("host_identity_verified")["price"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                verified_price,
                x="host_identity_verified",
                y="price",
                color="host_identity_verified",
                color_discrete_sequence=COLORS,
                title="Average Price by Verification Status"
            )

            show_chart(fig, "host_price")

    if "host_name" in filtered.columns:

        section(
            "Host Details",
            "Explore hosts with the highest listing activity."
        )

        host_table = (
            filtered.groupby("host_name")
            .agg(
                Total_Listings=("host_name", "size"),
                Average_Price=("price", "mean")
            )
            .reset_index()
            .sort_values("Total_Listings", ascending=False)
            .head(20)
        )

        st.dataframe(
            host_table,
            use_container_width=True,
            hide_index=True
        )


# ============================================================
# 13. CUSTOMER INSIGHTS
# ============================================================

elif page == "⭐ Customer Insights":

    heading(
        "Customer Insights",
        "Explore customer review activity, ratings and accommodation preferences."
    )

    left, right = st.columns(2)

    with left:

        if "number_of_reviews" in filtered.columns:

            review_data = filtered.dropna(
                subset=["number_of_reviews"]
            )

            review_data = review_data[
                review_data["number_of_reviews"] <=
                review_data["number_of_reviews"].quantile(0.99)
            ]

            fig = px.histogram(
                review_data,
                x="number_of_reviews",
                nbins=35,
                color_discrete_sequence=["#E8A44B"],
                title="Distribution of Customer Reviews"
            )

            show_chart(fig, "customer_reviews")

    with right:

        if "review_rate_number" in filtered.columns:

            ratings = (
                filtered["review_rate_number"]
                .value_counts()
                .sort_index()
                .reset_index()
            )

            ratings.columns = ["Rating", "Listings"]

            fig = px.bar(
                ratings,
                x="Rating",
                y="Listings",
                color="Listings",
                color_continuous_scale="Teal",
                title="Review Rating Distribution"
            )

            fig.update_layout(coloraxis_showscale=False)

            show_chart(fig, "customer_rating")

    left, right = st.columns(2)

    with left:

        if "room_type" in filtered.columns and "number_of_reviews" in filtered.columns:

            room_reviews = (
                filtered.groupby("room_type")["number_of_reviews"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                room_reviews,
                x="room_type",
                y="number_of_reviews",
                color="room_type",
                color_discrete_sequence=COLORS,
                title="Average Reviews by Room Type"
            )

            show_chart(fig, "customer_room_reviews")

    with right:

        if "neighbourhood_group" in filtered.columns and "number_of_reviews" in filtered.columns:

            location_reviews = (
                filtered.groupby("neighbourhood_group")
                ["number_of_reviews"]
                .sum()
                .reset_index()
                .sort_values("number_of_reviews", ascending=False)
            )

            fig = px.bar(
                location_reviews,
                x="neighbourhood_group",
                y="number_of_reviews",
                color="number_of_reviews",
                color_continuous_scale="Teal",
                title="Total Reviews by Location"
            )

            fig.update_layout(coloraxis_showscale=False)

            show_chart(fig, "customer_location_reviews")


# ============================================================
# 14. AVAILABILITY ANALYSIS
# ============================================================

elif page == "📅 Availability Analysis":

    heading(
        "Availability Analysis",
        "Explore property availability and instant-booking patterns."
    )

    if "availability_365" in filtered.columns:

        left, right = st.columns(2)

        with left:

            fig = px.histogram(
                filtered.dropna(subset=["availability_365"]),
                x="availability_365",
                nbins=35,
                color_discrete_sequence=["#159B91"],
                title="Availability Throughout the Year"
            )

            show_chart(fig, "availability_hist")

        with right:

            if "room_type" in filtered.columns:

                availability_room = (
                    filtered.groupby("room_type")["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    availability_room,
                    x="room_type",
                    y="availability_365",
                    color="room_type",
                    color_discrete_sequence=COLORS,
                    title="Average Availability by Room Type"
                )

                show_chart(fig, "availability_room")

    if "instant_bookable" in filtered.columns:

        section(
            "Instant Booking",
            "Compare listings based on their instant-booking status."
        )

        instant = (
            filtered["instant_bookable"]
            .fillna("Unknown")
            .value_counts()
            .reset_index()
        )

        instant.columns = ["Booking Status", "Listings"]

        fig = px.pie(
            instant,
            names="Booking Status",
            values="Listings",
            hole=0.55,
            color_discrete_sequence=COLORS,
            title="Instant Booking Distribution"
        )

        show_chart(fig, "availability_instant")


# ============================================================
# 15. DATASET EXPLORER
# ============================================================

elif page == "📁 Dataset Explorer":

    heading(
        "Dataset Explorer",
        "Search, inspect and download the Airbnb dataset."
    )

    section(
        "Search Records",
        "Search listing names, host names and neighbourhoods."
    )

    search = st.text_input(
        "Search your Airbnb dataset",
        placeholder="Enter a listing name, neighbourhood or host..."
    )

    display_df = filtered.copy()

    if search:

        search_columns = [
            col for col in [
                "listing_name",
                "neighbourhood",
                "neighbourhood_group",
                "host_name",
                "room_type"
            ]
            if col in display_df.columns
        ]

        if search_columns:

            mask = pd.Series(
                False,
                index=display_df.index
            )

            for col in search_columns:

                mask |= (
                    display_df[col]
                    .astype(str)
                    .str.contains(
                        search,
                        case=False,
                        na=False
                    )
                )

            display_df = display_df[mask]

    st.write(f"**Records found: {len(display_df):,}**")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Filtered CSV",
        data=display_df.to_csv(index=False).encode("utf-8"),
        file_name="Airbnb_Filtered_Data.csv",
        mime="text/csv"
    )

    section(
        "Dataset Quality",
        "Review missing values and the structure of your dataset."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi("Total Rows", f"{len(df):,}")

    with c2:
        kpi("Total Columns", f"{len(df.columns):,}")

    with c3:
        kpi(
            "Duplicate Rows",
            f"{raw_df.duplicated().sum():,}"
        )

    missing = (
        df.isnull()
        .sum()
        .reset_index()
    )

    missing.columns = ["Column", "Missing Values"]

    missing["Missing Percentage"] = (
        missing["Missing Values"] / len(df) * 100
    ).round(2)

    section("Missing Value Analysis")

    fig = px.bar(
        missing.nlargest(20, "Missing Values"),
        x="Column",
        y="Missing Values",
        color="Missing Values",
        color_continuous_scale="Teal",
        title="Top 20 Columns with Missing Values"
    )

    fig.update_layout(coloraxis_showscale=False)

    show_chart(fig, "missing_values")

    st.dataframe(
        missing.sort_values(
            "Missing Values",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    numeric_data = filtered.select_dtypes(
        include=np.number
    )

    section(
        "Correlation Analysis",
        "Explore relationships between numerical variables."
    )

    if numeric_data.shape[1] >= 2:

        fig = px.imshow(
            numeric_data.corr(),
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            aspect="auto",
            title="Numerical Feature Correlation Heatmap"
        )

        fig.update_layout(
            height=550,
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font_color="#263D53"
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="correlation_heatmap"
        )

    else:

        st.info("Not enough numerical columns for correlation analysis.")


# ============================================================
# 16. FOOTER
# ============================================================

st.markdown("---")

st.markdown("""
<div style="
text-align:center;
padding:20px;
color:#718096;
">
    <h3 style="color:#172C43;font-weight:800;">
        AIRBNB PROPERTY INTELLIGENCE
    </h3>
    <p>Professional Data Analytics & Interactive Visualisation</p>
    <p>Developed using Python | Pandas | Plotly | Streamlit</p>
</div>
""", unsafe_allow_html=True)
