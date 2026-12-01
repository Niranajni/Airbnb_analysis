import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from io import BytesIO

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Airbnb | Business Intelligence",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. PROFESSIONAL CSS DESIGN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
      linear-gradient(120deg, rgba(7,16,31,0.96), rgba(12,29,48,0.91)),
      url("https://images.unsplash.com/photo-1519608487953-e999c86e7455?auto=format&fit=crop&w=2000&q=85");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: #F4F7FB;
}

[data-testid="stHeader"] {
    background: rgba(0,0,0,0);
}

[data-testid="stSidebar"] {
    background: rgba(8, 20, 36, 0.97);
    border-right: 1px solid rgba(255,255,255,0.10);
}

[data-testid="stSidebar"] * {
    color: #F4F7FB;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

.hero {
    padding: 34px 38px;
    border-radius: 22px;
    background: linear-gradient(115deg, rgba(15,42,66,0.96),
                  rgba(15,85,102,0.88));
    border: 1px solid rgba(255,255,255,0.13);
    margin-bottom: 25px;
    box-shadow: 0 15px 40px rgba(0,0,0,0.20);
}

.hero h1 {
    font-size: 37px;
    font-weight: 800;
    color: #FFFFFF;
    margin-bottom: 8px;
}

.hero p {
    color: #C7D9E8;
    font-size: 15px;
}

.section-title {
    color: #F3F7FB;
    font-size: 23px;
    font-weight: 800;
    margin-top: 18px;
    margin-bottom: 5px;
}

.section-subtitle {
    color: #A9BED1;
    font-size: 13px;
    margin-bottom: 18px;
}

.metric-card {
    background: linear-gradient(145deg,
       rgba(22,47,70,0.92), rgba(12,31,50,0.94));
    border: 1px solid rgba(120,190,210,0.23);
    border-radius: 17px;
    padding: 19px 20px;
    min-height: 120px;
    box-shadow: 0 9px 25px rgba(0,0,0,0.16);
}

.metric-label {
    color: #AFC5D7;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 800;
    margin-top: 9px;
}

.metric-note {
    color: #48D6C5;
    font-size: 11px;
    margin-top: 5px;
}

.panel {
    background: rgba(13,31,49,0.88);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 18px;
    padding: 18px;
    margin-bottom: 18px;
}

div[data-testid="stTabs"] button {
    color: #DCE9F2;
    font-weight: 700;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #4DE0CE;
    border-bottom-color: #4DE0CE;
}

.stButton > button {
    background: linear-gradient(90deg,#087F8C,#16B8A6);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

.stDownloadButton > button {
    background: #117D8B;
    color: white;
    border-radius: 10px;
    border: none;
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 12px;
}

footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. DATA LOADING
# =========================================================

@st.cache_data(show_spinner=False)
def load_local_data(file_path, modified_time):
    return pd.read_csv(file_path, low_memory=False)


def load_uploaded_data(uploaded_file):
    return pd.read_csv(BytesIO(uploaded_file.getvalue()), low_memory=False)


def clean_data(data):

    df = data.copy()

    # Standardise all column names
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    # Remove completely empty rows and columns
    df = df.dropna(how="all")
    df = df.dropna(axis=1, how="all")

    # Standardise common column spellings
    rename_columns = {
        "name": "listing_name",
        "host_id": "host_id",
        "host_name": "host_name",
        "neighbourhood_group": "neighbourhood_group",
        "neighbourhood": "neighbourhood",
        "room_type": "room_type",
        "construction_year": "construction_year",
        "calculated_host_listings_count":
            "calculated_host_listings_count",
        "availability_365": "availability_365",
        "number_of_reviews": "number_of_reviews",
        "reviews_per_month": "reviews_per_month",
        "review_rate_number": "review_rate_number",
        "minimum_nights": "minimum_nights",
        "service_fee": "service_fee",
        "instant_bookable": "instant_bookable",
        "host_identity_verified": "host_identity_verified"
    }

    df = df.rename(columns=rename_columns)

    # Convert numeric columns
    numeric_columns = [
        "id", "host_id", "lat", "long", "price",
        "service_fee", "minimum_nights",
        "number_of_reviews", "reviews_per_month",
        "review_rate_number", "availability_365",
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

    # Convert date
    if "last_review" in df.columns:
        df["last_review"] = pd.to_datetime(
            df["last_review"], errors="coerce"
        )

    # Clean text columns
    text_columns = [
        "listing_name", "host_name", "neighbourhood_group",
        "neighbourhood", "room_type",
        "host_identity_verified", "instant_bookable",
        "cancellation_policy"
    ]

    for col in text_columns:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    # Standardise neighbourhood names
    if "neighbourhood" in df.columns:
        df["neighbourhood"] = df["neighbourhood"].replace({
            "manhatan": "Manhattan",
            "brookln": "Brooklyn"
        })

    # Remove duplicate records
    df = df.drop_duplicates()

    return df


# =========================================================
# 4. SIDEBAR
# =========================================================

st.sidebar.markdown("## 🏙️ AIRBNB ANALYTICS")
st.sidebar.caption("Business Intelligence Platform")

st.sidebar.markdown("---")

uploaded_file = st.sidebar.file_uploader(
    "📂 Upload Airbnb CSV Dataset",
    type=["csv"]
)

if st.sidebar.button("🔄 Refresh Dashboard", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

# Load uploaded file or local dataset
try:
    if uploaded_file is not None:
        raw_df = load_uploaded_data(uploaded_file)
        source_name = uploaded_file.name
    else:
        possible_paths = [
            Path("../Datasets/Airbnb_Open_Data.csv"),
            Path("Datasets/Airbnb_Open_Data.csv"),
            Path("Airbnb_Open_Data.csv")
        ]

        dataset_path = next(
            (p for p in possible_paths if p.exists()), None
        )

        if dataset_path is None:
            st.warning(
                "Please upload Airbnb_Open_Data.csv using the "
                "sidebar upload button, or place it in the Datasets folder."
            )
            st.stop()

        raw_df = load_local_data(
            str(dataset_path.resolve()),
            dataset_path.stat().st_mtime
        )
        source_name = dataset_path.name

except Exception as e:
    st.error(f"Could not load the dataset: {e}")
    st.stop()

df = clean_data(raw_df)

if df.empty:
    st.error("The dataset is empty after loading.")
    st.stop()


# =========================================================
# 5. CHECK IMPORTANT COLUMNS
# =========================================================

required_columns = ["price", "room_type"]

missing = [c for c in required_columns if c not in df.columns]

if missing:
    st.error(f"Required columns missing from dataset: {missing}")
    st.stop()


# =========================================================
# 6. FILTERS
# =========================================================

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎯 Dashboard Filters")

filtered_df = df.copy()

if "neighbourhood_group" in df.columns:
    locations = sorted(
        df["neighbourhood_group"].dropna().astype(str).unique()
    )

    selected_locations = st.sidebar.multiselect(
        "Neighbourhood Group",
        locations,
        default=locations
    )

    if selected_locations:
        filtered_df = filtered_df[
            filtered_df["neighbourhood_group"].astype(str).isin(
                selected_locations
            )
        ]

if "neighbourhood" in filtered_df.columns:
    neighbourhoods = sorted(
        filtered_df["neighbourhood"].dropna().astype(str).unique()
    )

    selected_neighbourhoods = st.sidebar.multiselect(
        "Neighbourhood",
        neighbourhoods
    )

    if selected_neighbourhoods:
        filtered_df = filtered_df[
            filtered_df["neighbourhood"].astype(str).isin(
                selected_neighbourhoods
            )
        ]

if "room_type" in filtered_df.columns:
    room_types = sorted(
        filtered_df["room_type"].dropna().astype(str).unique()
    )

    selected_rooms = st.sidebar.multiselect(
        "Room Type",
        room_types,
        default=room_types
    )

    if selected_rooms:
        filtered_df = filtered_df[
            filtered_df["room_type"].astype(str).isin(selected_rooms)
        ]

if "price" in filtered_df.columns:
    valid_prices = filtered_df["price"].dropna()

    if not valid_prices.empty:
        min_price = float(valid_prices.min())
        max_price = float(valid_prices.max())

        if min_price < max_price:
            price_range = st.sidebar.slider(
                "Price Range ($)",
                min_value=int(min_price),
                max_value=int(max_price),
                value=(int(min_price), int(max_price))
            )

            filtered_df = filtered_df[
                filtered_df["price"].between(
                    price_range[0], price_range[1]
                )
            ]

if "host_identity_verified" in filtered_df.columns:
    verification_options = sorted(
        filtered_df["host_identity_verified"]
        .dropna().astype(str).unique()
    )

    selected_verification = st.sidebar.multiselect(
        "Host Verification",
        verification_options,
        default=verification_options
    )

    if selected_verification:
        filtered_df = filtered_df[
            filtered_df["host_identity_verified"]
            .astype(str).isin(selected_verification)
        ]

if "instant_bookable" in filtered_df.columns:
    booking_options = sorted(
        filtered_df["instant_bookable"]
        .dropna().astype(str).unique()
    )

    selected_booking = st.sidebar.multiselect(
        "Instant Bookable",
        booking_options,
        default=booking_options
    )

    if selected_booking:
        filtered_df = filtered_df[
            filtered_df["instant_bookable"]
            .astype(str).isin(selected_booking)
        ]


# =========================================================
# 7. CHART DESIGN SETTINGS
# =========================================================

CHART_COLORS = [
    "#22D3C5",
    "#3B82F6",
    "#A78BFA",
    "#F59E0B",
    "#F472B6",
    "#34D399",
    "#60A5FA",
    "#F87171"
]


def style_chart(fig, height=390):

    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="DM Sans",
            color="#E6F0F7",
            size=12
        ),
        title=dict(
            font=dict(size=17, color="#FFFFFF"),
            x=0.02
        ),
        margin=dict(l=20, r=20, t=65, b=35),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#D5E5EF")
        ),
        xaxis=dict(
            gridcolor="rgba(255,255,255,0.08)",
            zerolinecolor="rgba(255,255,255,0.08)"
        ),
        yaxis=dict(
            gridcolor="rgba(255,255,255,0.08)",
            zerolinecolor="rgba(255,255,255,0.08)"
        )
    )

    return fig


def show_chart(fig, key):
    st.plotly_chart(
        style_chart(fig),
        use_container_width=True,
        key=key
    )


def metric_card(label, value, note="Based on selected filters"):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def money(value):
    if pd.isna(value):
        return "$0"
    return f"${value:,.0f}"


# =========================================================
# 8. HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <h1>🏙️ Airbnb Business Intelligence</h1>
    <p>
       Discover property trends, understand pricing, evaluate hosts,
       and explore customer behaviour through interactive analytics.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Dataset: {source_name}  |  "
    f"Showing {len(filtered_df):,} of {len(df):,} records"
)

if filtered_df.empty:
    st.warning("No records match the selected filters. Change your filters.")
    st.stop()


# =========================================================
# 9. KEY PERFORMANCE INDICATORS
# =========================================================

st.markdown('<div class="section-title">Executive Overview</div>',
            unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Key indicators for the selected listings</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    metric_card("Total Listings", f"{len(filtered_df):,}")

with c2:
    metric_card(
        "Average Price",
        money(filtered_df["price"].mean())
    )

with c3:
    metric_card(
        "Average Reviews",
        f"{filtered_df['number_of_reviews'].mean():.1f}"
        if "number_of_reviews" in filtered_df.columns else "N/A"
    )

with c4:
    metric_card(
        "Average Availability",
        f"{filtered_df['availability_365'].mean():.0f} days"
        if "availability_365" in filtered_df.columns else "N/A"
    )

with c5:
    metric_card(
        "Unique Hosts",
        f"{filtered_df['host_id'].nunique():,}"
        if "host_id" in filtered_df.columns else "N/A"
    )


# =========================================================
# 10. DASHBOARD TABS
# =========================================================

tabs = st.tabs([
    "📊 Overview",
    "🗺️ Location Map",
    "💰 Pricing",
    "👤 Host Analytics",
    "⭐ Customer Insights",
    "📅 Availability",
    "📁 Data Explorer"
])


# =========================================================
# TAB 1 - OVERVIEW
# =========================================================

with tabs[0]:

    st.markdown("### Market Overview")
    st.caption("Explore the distribution of listings and accommodation types.")

    left, right = st.columns(2)

    with left:
        if "room_type" in filtered_df.columns:
            room_data = (
                filtered_df["room_type"]
                .value_counts()
                .reset_index()
            )
            room_data.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_data,
                names="Room Type",
                values="Listings",
                hole=0.58,
                color_discrete_sequence=CHART_COLORS,
                title="Listing Distribution by Room Type"
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )
            show_chart(fig, "overview_room_pie")

    with right:
        if "neighbourhood_group" in filtered_df.columns:
            location_data = (
                filtered_df["neighbourhood_group"]
                .value_counts()
                .head(10)
                .reset_index()
            )
            location_data.columns = ["Location", "Listings"]

            fig = px.bar(
                location_data,
                x="Location",
                y="Listings",
                color="Listings",
                color_continuous_scale="Teal",
                title="Top Locations by Number of Listings"
            )
            fig.update_layout(coloraxis_showscale=False)
            show_chart(fig, "overview_location_bar")

    left, right = st.columns(2)

    with left:
        if "price" in filtered_df.columns:
            price_data = filtered_df[
                filtered_df["price"].between(
                    filtered_df["price"].quantile(0.01),
                    filtered_df["price"].quantile(0.99)
                )
            ]

            fig = px.histogram(
                price_data,
                x="price",
                nbins=35,
                title="Distribution of Listing Prices",
                color_discrete_sequence=["#22D3C5"]
            )
            fig.update_layout(xaxis_title="Price ($)",
                              yaxis_title="Number of Listings")
            show_chart(fig, "overview_price_hist")

    with right:
        if "minimum_nights" in filtered_df.columns:
            nights_data = filtered_df[
                filtered_df["minimum_nights"].between(1, 60)
            ]

            fig = px.histogram(
                nights_data,
                x="minimum_nights",
                nbins=30,
                title="Minimum Nights Distribution",
                color_discrete_sequence=["#A78BFA"]
            )
            show_chart(fig, "overview_nights_hist")

    st.markdown("### Business Highlights")

    if "neighbourhood" in filtered_df.columns:
        top_area = filtered_df["neighbourhood"].mode()
        if not top_area.empty:
            st.info(f"Most frequently listed neighbourhood: **{top_area.iloc[0]}**")

    if "room_type" in filtered_df.columns:
        popular_room = filtered_df["room_type"].mode()
        if not popular_room.empty:
            st.info(f"Most common room type: **{popular_room.iloc[0]}**")

    if "price" in filtered_df.columns:
        st.info(
            f"Median listing price in the selected data: "
            f"**{money(filtered_df['price'].median())}**"
        )


# =========================================================
# TAB 2 - LOCATION MAP
# =========================================================

with tabs[1]:

    st.markdown("### Geographic Listing Explorer")
    st.caption(
        "Explore the geographic distribution of Airbnb properties. "
        "Each marker represents a listing."
    )

    if {"lat", "long"}.issubset(filtered_df.columns):

        map_df = filtered_df.dropna(subset=["lat", "long"]).copy()

        map_df = map_df[
            map_df["lat"].between(-90, 90)
            & map_df["long"].between(-180, 180)
        ]

        # Limit map points for browser performance
        if len(map_df) > 12000:
            map_df = map_df.sample(12000, random_state=42)

        if not map_df.empty:

            color_column = (
                "room_type" if "room_type" in map_df.columns else None
            )

            hover_columns = [
                c for c in [
                    "listing_name", "neighbourhood",
                    "price", "room_type"
                ] if c in map_df.columns
            ]

            fig = px.scatter_mapbox(
                map_df,
                lat="lat",
                lon="long",
                color=color_column,
                hover_name=(
                    "listing_name"
                    if "listing_name" in map_df.columns else None
                ),
                hover_data=hover_columns,
                zoom=9,
                height=620,
                color_discrete_sequence=CHART_COLORS,
                title="Airbnb Listing Locations"
            )

            fig.update_layout(
                mapbox_style="open-street-map",
                mapbox=dict(
                    center=dict(
                        lat=map_df["lat"].median(),
                        lon=map_df["long"].median()
                    )
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#FFFFFF",
                margin=dict(l=0, r=0, t=55, b=0)
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                key="airbnb_location_map"
            )

            st.caption(
                f"Map displays {len(map_df):,} valid geographic records. "
                "For performance, large datasets are sampled."
            )

        else:
            st.warning("No valid latitude and longitude records found.")

    else:
        st.warning("The dataset needs 'lat' and 'long' columns for the map.")


# =========================================================
# TAB 3 - PRICING ANALYSIS
# =========================================================

with tabs[2]:

    st.markdown("### Pricing & Revenue Insights")
    st.caption(
        "Understand price distribution and compare accommodation costs."
    )

    if "price" in filtered_df.columns:

        price_df = filtered_df.dropna(subset=["price"]).copy()
        price_df = price_df[price_df["price"] >= 0]

        left, right = st.columns(2)

        with left:
            if "room_type" in price_df.columns:
                fig = px.box(
                    price_df,
                    x="room_type",
                    y="price",
                    color="room_type",
                    color_discrete_sequence=CHART_COLORS,
                    title="Price Comparison by Room Type"
                )
                fig.update_layout(
                    xaxis_title="Room Type",
                    yaxis_title="Price ($)"
                )
                show_chart(fig, "pricing_room_box")

        with right:
            if "neighbourhood_group" in price_df.columns:
                avg_price = (
                    price_df.groupby("neighbourhood_group")["price"]
                    .mean()
                    .sort_values(ascending=False)
                    .reset_index()
                )

                fig = px.bar(
                    avg_price,
                    x="neighbourhood_group",
                    y="price",
                    color="price",
                    color_continuous_scale="Teal",
                    title="Average Price by Location"
                )
                fig.update_layout(
                    xaxis_title="Neighbourhood Group",
                    yaxis_title="Average Price ($)",
                    coloraxis_showscale=False
                )
                show_chart(fig, "pricing_location_bar")

        left, right = st.columns(2)

        with left:
            if "room_type" in price_df.columns:
                avg_room_price = (
                    price_df.groupby("room_type")["price"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    avg_room_price,
                    x="room_type",
                    y="price",
                    color="room_type",
                    color_discrete_sequence=CHART_COLORS,
                    title="Average Price by Room Type"
                )
                show_chart(fig, "pricing_room_bar")

        with right:
            if "service_fee" in price_df.columns:
                fee_data = price_df.dropna(
                    subset=["price", "service_fee"]
                )

                fig = px.scatter(
                    fee_data.sample(
                        min(5000, len(fee_data)),
                        random_state=42
                    ),
                    x="price",
                    y="service_fee",
                    color=(
                        "room_type"
                        if "room_type" in fee_data.columns else None
                    ),
                    title="Listing Price vs Service Fee",
                    opacity=0.65
                )
                show_chart(fig, "pricing_fee_scatter")

        st.markdown("### Pricing Summary")

        p1, p2, p3 = st.columns(3)

        with p1:
            metric_card("Minimum Price", money(price_df["price"].min()))

        with p2:
            metric_card("Median Price", money(price_df["price"].median()))

        with p3:
            metric_card("Maximum Price", money(price_df["price"].max()))

    else:
        st.warning("Price column is not available.")


# =========================================================
# TAB 4 - HOST ANALYTICS
# =========================================================

with tabs[3]:

    st.markdown("### Host Performance")
    st.caption(
        "Explore host activity, verification status, and listing counts."
    )

    if "host_id" in filtered_df.columns:

        host_counts = (
            filtered_df.groupby("host_id")
            .size()
            .reset_index(name="Listings")
            .sort_values("Listings", ascending=False)
            .head(15)
        )

        fig = px.bar(
            host_counts,
            x="host_id",
            y="Listings",
            title="Top 15 Hosts by Listing Count",
            color="Listings",
            color_continuous_scale="Teal"
        )
        fig.update_layout(
            xaxis_title="Host ID",
            yaxis_title="Number of Listings",
            coloraxis_showscale=False
        )
        show_chart(fig, "host_top_listings")

    left, right = st.columns(2)

    with left:
        if "host_identity_verified" in filtered_df.columns:
            verification = (
                filtered_df["host_identity_verified"]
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
                color_discrete_sequence=CHART_COLORS,
                title="Host Verification Distribution"
            )
            show_chart(fig, "host_verification_pie")

    with right:
        if {
            "host_identity_verified", "price"
        }.issubset(filtered_df.columns):

            verified_price = (
                filtered_df.groupby("host_identity_verified")["price"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                verified_price,
                x="host_identity_verified",
                y="price",
                color="host_identity_verified",
                color_discrete_sequence=CHART_COLORS,
                title="Average Price by Host Verification"
            )
            show_chart(fig, "host_verification_price")

    if "host_name" in filtered_df.columns:
        st.markdown("### Host Listing Details")

        host_table = (
            filtered_df.groupby("host_name")
            .agg(
                Total_Listings=("host_name", "size"),
                Average_Price=("price", "mean")
            )
            .sort_values("Total_Listings", ascending=False)
            .head(15)
            .reset_index()
        )

        st.dataframe(
            host_table,
            use_container_width=True,
            hide_index=True
        )


# =========================================================
# TAB 5 - CUSTOMER INSIGHTS
# =========================================================

with tabs[4]:

    st.markdown("### Customer & Review Insights")
    st.caption(
        "Explore review activity and understand patterns in guest feedback."
    )

    left, right = st.columns(2)

    with left:
        if "number_of_reviews" in filtered_df.columns:

            review_data = filtered_df[
                filtered_df["number_of_reviews"].between(
                    0,
                    filtered_df["number_of_reviews"].quantile(0.99)
                )
            ]

            fig = px.histogram(
                review_data,
                x="number_of_reviews",
                nbins=35,
                color_discrete_sequence=["#F59E0B"],
                title="Distribution of Number of Reviews"
            )
            show_chart(fig, "review_distribution")

    with right:
        if "review_rate_number" in filtered_df.columns:

            rating_data = (
                filtered_df["review_rate_number"]
                .dropna()
                .value_counts()
                .sort_index()
                .reset_index()
            )
            rating_data.columns = ["Rating", "Listings"]

            fig = px.bar(
                rating_data,
                x="Rating",
                y="Listings",
                color="Listings",
                color_continuous_scale="Sunset",
                title="Review Rating Distribution"
            )
            fig.update_layout(coloraxis_showscale=False)
            show_chart(fig, "review_rating")

    left, right = st.columns(2)

    with left:
        if {
            "room_type", "number_of_reviews"
        }.issubset(filtered_df.columns):

            room_reviews = (
                filtered_df.groupby("room_type")["number_of_reviews"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                room_reviews,
                x="room_type",
                y="number_of_reviews",
                color="room_type",
                color_discrete_sequence=CHART_COLORS,
                title="Average Reviews by Room Type"
            )
            show_chart(fig, "review_room_type")

    with right:
        if {
            "neighbourhood_group", "number_of_reviews"
        }.issubset(filtered_df.columns):

            location_reviews = (
                filtered_df.groupby("neighbourhood_group")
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
            show_chart(fig, "review_location")

    if "reviews_per_month" in filtered_df.columns:
        st.markdown("### Monthly Review Activity")

        monthly = filtered_df.dropna(subset=["reviews_per_month"])

        fig = px.histogram(
            monthly,
            x="reviews_per_month",
            nbins=30,
            color_discrete_sequence=["#A78BFA"],
            title="Reviews Per Month Distribution"
        )
        show_chart(fig, "review_monthly")


# =========================================================
# TAB 6 - AVAILABILITY ANALYSIS
# =========================================================

with tabs[5]:

    st.markdown("### Availability & Booking Insights")
    st.caption(
        "Understand property availability and booking-related patterns."
    )

    if "availability_365" in filtered_df.columns:

        availability_df = filtered_df.dropna(
            subset=["availability_365"]
        )

        left, right = st.columns(2)

        with left:
            fig = px.histogram(
                availability_df,
                x="availability_365",
                nbins=35,
                color_discrete_sequence=["#22D3C5"],
                title="Availability Throughout the Year"
            )
            fig.update_layout(
                xaxis_title="Available Days",
                yaxis_title="Number of Listings"
            )
            show_chart(fig, "availability_hist")

        with right:
            if "room_type" in availability_df.columns:
                availability_room = (
                    availability_df.groupby("room_type")
                    ["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    availability_room,
                    x="room_type",
                    y="availability_365",
                    color="room_type",
                    color_discrete_sequence=CHART_COLORS,
                    title="Average Availability by Room Type"
                )
                show_chart(fig, "availability_room")

        if "instant_bookable" in availability_df.columns:
            booking = (
                availability_df["instant_bookable"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )
            booking.columns = ["Instant Bookable", "Listings"]

            fig = px.pie(
                booking,
                names="Instant Bookable",
                values="Listings",
                hole=0.55,
                color_discrete_sequence=CHART_COLORS,
                title="Instant Booking Distribution"
            )
            show_chart(fig, "availability_booking")

        st.markdown("### Availability Summary")

        a1, a2, a3 = st.columns(3)

        with a1:
            metric_card(
                "Average Available Days",
                f"{availability_df['availability_365'].mean():.0f}"
            )

        with a2:
            metric_card(
                "Maximum Available Days",
                f"{availability_df['availability_365'].max():.0f}"
            )

        with a3:
            metric_card(
                "Minimum Available Days",
                f"{availability_df['availability_365'].min():.0f}"
            )

    else:
        st.warning("Availability column is not available.")


# =========================================================
# TAB 7 - DATA EXPLORER
# =========================================================

with tabs[6]:

    st.markdown("### Dataset Explorer")
    st.caption(
        "Search, inspect, and download the records after applying filters."
    )

    search_text = st.text_input(
        "🔍 Search listings, neighbourhoods, or host names"
    )

    display_df = filtered_df.copy()

    if search_text:
        searchable_columns = [
            c for c in [
                "listing_name", "neighbourhood",
                "neighbourhood_group", "host_name",
                "room_type"
            ] if c in display_df.columns
        ]

        if searchable_columns:
            search_mask = pd.Series(
                False, index=display_df.index
            )

            for col in searchable_columns:
                search_mask |= (
                    display_df[col]
                    .astype(str)
                    .str.contains(
                        search_text,
                        case=False,
                        na=False
                    )
                )

            display_df = display_df[search_mask]

    st.write(f"**Records found:** {len(display_df):,}")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = display_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Dataset",
        data=csv_data,
        file_name="Airbnb_Filtered_Data.csv",
        mime="text/csv"
    )

    st.markdown("### Dataset Information")

    info1, info2, info3 = st.columns(3)

    with info1:
        metric_card("Rows", f"{len(df):,}")

    with info2:
        metric_card("Columns", f"{len(df.columns):,}")

    with info3:
        metric_card(
            "Duplicate Rows",
            f"{raw_df.duplicated().sum():,}"
        )

    st.markdown("### Missing Values")

    missing_data = (
        df.isnull()
        .sum()
        .reset_index()
    )
    missing_data.columns = ["Column", "Missing Values"]
    missing_data["Missing Percentage"] = (
        missing_data["Missing Values"] / len(df) * 100
    ).round(2)

    missing_data = missing_data.sort_values(
        "Missing Values", ascending=False
    )

    fig = px.bar(
        missing_data.head(20),
        x="Column",
        y="Missing Values",
        color="Missing Values",
        color_continuous_scale="Sunset",
        title="Top 20 Columns with Missing Values"
    )
    fig.update_layout(coloraxis_showscale=False)
    show_chart(fig, "missing_values_chart")

    st.dataframe(
        missing_data,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Correlation Analysis")

    numeric_data = filtered_df.select_dtypes(
        include=np.number
    )

    if numeric_data.shape[1] >= 2:
        corr = numeric_data.corr()

        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            aspect="auto",
            title="Numeric Feature Correlation Heatmap"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#FFFFFF",
            height=550
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="correlation_heatmap"
        )
    else:
        st.info("Not enough numeric columns for correlation analysis.")


# =========================================================
# 11. FOOTER
# =========================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:20px 5px; color:#AFC5D7;">
    <h4 style="color:#FFFFFF;">AIRBNB BUSINESS INTELLIGENCE</h4>
    <p>Interactive Data Analytics | Python | Streamlit | Plotly</p>
    <p>Built for data exploration and business insights.</p>
</div>
""", unsafe_allow_html=True)
