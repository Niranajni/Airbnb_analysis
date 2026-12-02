import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from datetime import datetime
from io import BytesIO

# ==========================================================
# AIRBNB PRO ANALYTICS DASHBOARD
# Run: streamlit run app.py
# ==========================================================

st.set_page_config(
    page_title="Airbnb Pro Analytics",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------------
# THEME SETTINGS
# ----------------------------------------------------------

with st.sidebar:
    st.markdown("## 🏡 Airbnb Pro")
    st.caption("Market Intelligence Dashboard")

    st.markdown("### 📂 Upload Your Dataset")
    uploaded_file = st.file_uploader(
        "Upload Airbnb CSV File",
        type=["csv"],
        help="Upload your Airbnb_Open_Data CSV file here."
    )

    if uploaded_file is not None:
        st.success(f"Uploaded: {uploaded_file.name}")

    st.markdown("---")

    theme_choice = st.selectbox(
        "🎨 Select Dashboard Theme",
        ["Midnight Dark", "Ocean Blue", "Pearl Light", "Forest Green"]
    )

themes = {
    "Midnight Dark": {
        "bg": "#101827",
        "panel": "#192538",
        "text": "#F1F5F9",
        "muted": "#A8B5C7",
        "accent": "#36C2B4",
        "accent2": "#8B9CF4",
        "border": "#2B3B52",
        "plot": "plotly_dark"
    },
    "Ocean Blue": {
        "bg": "#EFF6FF",
        "panel": "#FFFFFF",
        "text": "#102A43",
        "muted": "#52677D",
        "accent": "#087EBC",
        "accent2": "#6C63D9",
        "border": "#D7E5F4",
        "plot": "plotly_white"
    },
    "Pearl Light": {
        "bg": "#F5F7FB",
        "panel": "#FFFFFF",
        "text": "#172B4D",
        "muted": "#64748B",
        "accent": "#167D8D",
        "accent2": "#5276D9",
        "border": "#E5EAF1",
        "plot": "plotly_white"
    },
    "Forest Green": {
        "bg": "#F1F7F2",
        "panel": "#FFFFFF",
        "text": "#173B2B",
        "muted": "#617568",
        "accent": "#247A55",
        "accent2": "#B07A3F",
        "border": "#DCE9DF",
        "plot": "plotly_white"
    }
}

T = themes[theme_choice]

# ----------------------------------------------------------
# CUSTOM CSS
# ----------------------------------------------------------

st.markdown(f"""
<style>

.stApp {{
    background-color: {T['bg']};
    color: {T['text']};
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stSidebar"] {{
    background-color: {T['panel']};
    border-right: 1px solid {T['border']};
}}

[data-testid="stSidebar"] * {{
    color: {T['text']};
}}

.block-container {{
    padding-top: 1.2rem;
    padding-bottom: 3rem;
    max-width: 1550px;
}}

h1, h2, h3, h4 {{
    color: {T['text']} !important;
}}

p, label, .stCaption {{
    color: {T['muted']};
}}

/* Horizontal sliding navigation */

div[role="radiogroup"] {{
    display: flex;
    flex-wrap: nowrap;
    gap: 8px;
    overflow-x: auto;
    padding: 12px;
    margin: 10px 0 20px 0;
    background: {T['panel']};
    border: 1px solid {T['border']};
    border-radius: 16px;
    box-shadow: 0 8px 24px rgba(0,0,0,.12);
}}

div[role="radiogroup"] label {{
    white-space: nowrap;
    border: 1px solid {T['border']};
    border-radius: 11px;
    padding: 9px 14px;
    background: {T['bg']};
}}

div[role="radiogroup"] label:has(input:checked) {{
    background: {T['accent']};
    border-color: {T['accent']};
}}

div[role="radiogroup"] label p {{
    font-weight: 700;
}}

/* KPI Cards */

div[data-testid="stMetric"] {{
    background: {T['panel']};
    border: 1px solid {T['border']};
    padding: 18px;
    border-radius: 16px;
    box-shadow: 0 5px 18px rgba(20,40,70,.08);
}}

div[data-testid="stMetric"] label {{
    color: {T['muted']} !important;
    font-size: 0.8rem;
}}

div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
    color: {T['text']} !important;
}}

/* Hero Banner */

.hero {{
    background:
    linear-gradient(
        100deg,
        rgba(10,20,36,.96),
        rgba(13,43,59,.88),
        rgba(12,54,65,.72)
    ),
    url("https://images.unsplash.com/photo-1511818966892-d7d671e672a2?auto=format&fit=crop&w=1800&q=85")
    center/cover;

    border: 1px solid {T['border']};
    border-radius: 22px;
    padding: 32px;
    margin-bottom: 20px;
}}

.hero-kicker {{
    color: #36C2B4;
    font-weight: 800;
    letter-spacing: .12em;
    font-size: .75rem;
    text-transform: uppercase;
}}

.hero h1 {{
    color: white !important;
    font-size: 2.3rem;
    margin-bottom: 8px;
}}

.hero p {{
    color: #E2E8F0 !important;
    font-size: 1rem;
}}

.section-note {{
    color: {T['muted']};
    margin-bottom: 18px;
}}

div[data-testid="stPlotlyChart"] {{
    background: {T['panel']};
    border: 1px solid {T['border']};
    border-radius: 16px;
    padding: 8px;
}}

.stButton button,
.stDownloadButton button {{
    border-radius: 10px;
    font-weight: 650;
}}

hr {{
    border-color: {T['border']};
}}

</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------
# HELPER FUNCTIONS
# ----------------------------------------------------------

def clean_text(series):
    return (
        series.astype("string")
        .str.strip()
        .replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    )


def money_to_num(series):
    return pd.to_numeric(
        series.astype("string")
        .str.replace(r"[$,]", "", regex=True)
        .str.replace(r"\s+", "", regex=True),
        errors="coerce"
    )


def make_chart(fig, height=400):
    fig.update_layout(
        template=T["plot"],
        height=height,
        margin=dict(l=20, r=20, t=55, b=20),
        font=dict(
            family="Arial",
            color=T["text"]
        ),
        paper_bgcolor=T["panel"],
        plot_bgcolor=T["panel"],
        title_font=dict(size=17, color=T["text"]),
        legend_title_text=""
    )

    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor=T["border"], zeroline=False)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displaylogo": False}
    )


def section(title, subtitle=None, emoji=""):
    st.markdown(f"### {emoji} {title}")

    if subtitle:
        st.markdown(
            f'<div class="section-note">{subtitle}</div>',
            unsafe_allow_html=True
        )


def metric_row(items):
    cols = st.columns(len(items))

    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


def standardize_location(value):
    if pd.isna(value):
        return "Unknown"

    raw = str(value).strip()
    key = raw.lower().replace("_", " ").replace("-", " ")

    fixes = {
        "brooklin": "Brooklyn",
        "brooklyn": "Brooklyn",
        "manhatan": "Manhattan",
        "manhattan": "Manhattan",
        "bronx": "Bronx",
        "queens": "Queens",
        "staten island": "Staten Island",
        "statenisland": "Staten Island"
    }

    return fixes.get(key, raw.title())


def standardize_room(value):
    if pd.isna(value):
        return "Unknown"

    raw = str(value).strip().lower()

    fixes = {
        "entire home/apt": "Entire home/apt",
        "entire home or apartment": "Entire home/apt",
        "private room": "Private room",
        "shared room": "Shared room",
        "hotel room": "Hotel room"
    }

    return fixes.get(raw, raw.title())


# ----------------------------------------------------------
# LOAD DATASET
# ----------------------------------------------------------

if uploaded_file is not None:
    try:
        raw = pd.read_csv(
            BytesIO(uploaded_file.getvalue()),
            low_memory=False
        )
        source_name = uploaded_file.name

    except Exception as e:
        st.error(f"Unable to read CSV file: {e}")
        st.stop()

else:
    possible_files = [
        Path("Airbnb_Open_Data.csv"),
        Path("Airbnb_Open_Data(1).csv"),
        Path("Datasets/Airbnb_Open_Data.csv"),
        Path("Datasets/Airbnb_Open_Data(1).csv"),
        Path("../Datasets/Airbnb_Open_Data.csv")
    ]

    data_path = next(
        (file for file in possible_files if file.exists()),
        None
    )

    if data_path is None:
        st.markdown("""
        <div class="hero">
            <div class="hero-kicker">Airbnb Market Intelligence</div>
            <h1>Welcome to Airbnb Pro Analytics 🏡</h1>
            <p>
                Explore Airbnb listings, locations, prices,
                hosts, reviews and availability.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.info(
            "Please upload your Airbnb CSV using the upload option "
            "in the left sidebar."
        )
        st.stop()

    try:
        raw = pd.read_csv(data_path, low_memory=False)
        source_name = data_path.name

    except Exception as e:
        st.error(f"Unable to read dataset: {e}")
        st.stop()


if raw.empty:
    st.error("The uploaded CSV file is empty.")
    st.stop()


# ----------------------------------------------------------
# DATA CLEANING AND COLUMN STANDARDIZATION
# ----------------------------------------------------------

df = raw.copy()

df.columns = [
    str(col).strip().lower().replace(" ", "_").replace("-", "_")
    for col in df.columns
]

aliases = {
    "neighbourhood_group": [
        "neighbourhood_group",
        "neighborhood_group",
        "borough"
    ],
    "neighbourhood": [
        "neighbourhood",
        "neighborhood",
        "area"
    ],
    "room_type": [
        "room_type",
        "property_type"
    ],
    "price": [
        "price",
        "nightly_price"
    ],
    "host_id": [
        "host_id"
    ],
    "host_name": [
        "host_name"
    ],
    "host_identity_verified": [
        "host_identity_verified",
        "host_verified"
    ],
    "number_of_reviews": [
        "number_of_reviews",
        "reviews_count"
    ],
    "reviews_per_month": [
        "reviews_per_month"
    ],
    "availability_365": [
        "availability_365",
        "availability"
    ],
    "minimum_nights": [
        "minimum_nights",
        "min_nights"
    ],
    "latitude": [
        "latitude",
        "lat"
    ],
    "longitude": [
        "longitude",
        "long",
        "lng"
    ],
    "instant_bookable": [
        "instant_bookable"
    ],
    "review_rate_number": [
        "review_rate_number",
        "review_rating",
        "rating"
    ],
    "calculated_host_listings_count": [
        "calculated_host_listings_count",
        "host_listings_count"
    ],
    "last_review": [
        "last_review"
    ]
}

for target, options in aliases.items():
    if target not in df.columns:
        for option in options:
            if option in df.columns:
                df[target] = df[option]
                break


text_columns = [
    "neighbourhood_group",
    "neighbourhood",
    "room_type",
    "host_identity_verified",
    "instant_bookable",
    "host_name"
]

for col in text_columns:
    if col in df.columns:
        df[col] = clean_text(df[col])


if "neighbourhood_group" in df.columns:
    df["neighbourhood_group"] = (
        df["neighbourhood_group"].apply(standardize_location)
    )

if "neighbourhood" in df.columns:
    df["neighbourhood"] = (
        df["neighbourhood"]
        .astype("string")
        .str.strip()
        .str.title()
    )

if "room_type" in df.columns:
    df["room_type"] = df["room_type"].apply(standardize_room)


numeric_columns = [
    "price",
    "service_fee",
    "number_of_reviews",
    "reviews_per_month",
    "availability_365",
    "minimum_nights",
    "latitude",
    "longitude",
    "review_rate_number",
    "calculated_host_listings_count",
    "construction_year"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = money_to_num(df[col])


if "last_review" in df.columns:
    df["last_review"] = pd.to_datetime(
        df["last_review"],
        errors="coerce"
    )


if "price" in df.columns:
    df.loc[df["price"] <= 0, "price"] = np.nan

if "availability_365" in df.columns:
    df.loc[
        ~df["availability_365"].between(0, 365),
        "availability_365"
    ] = np.nan


# ----------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------

with st.sidebar:
    st.markdown("---")
    st.markdown("### 🎛️ Dashboard Filters")
    st.caption("Filters update the dashboard charts and KPIs.")

    if st.button("🔄 Refresh Dashboard", use_container_width=True):
        st.rerun()


filtered = df.copy()

with st.sidebar:

    if "neighbourhood_group" in df.columns:
        values = sorted(
            df["neighbourhood_group"].dropna().unique().tolist()
        )

        selected = st.multiselect(
            "Neighbourhood Group",
            values,
            default=values
        )

        if selected:
            filtered = filtered[
                filtered["neighbourhood_group"].isin(selected)
            ]

    if "neighbourhood" in df.columns:
        values = sorted(
            filtered["neighbourhood"].dropna().unique().tolist()
        )

        selected = st.multiselect(
            "Neighbourhood",
            values,
            default=[]
        )

        if selected:
            filtered = filtered[
                filtered["neighbourhood"].isin(selected)
            ]

    if "room_type" in df.columns:
        values = sorted(
            df["room_type"].dropna().unique().tolist()
        )

        selected = st.multiselect(
            "Room Type",
            values,
            default=values
        )

        if selected:
            filtered = filtered[
                filtered["room_type"].isin(selected)
            ]

    if "price" in df.columns and df["price"].notna().any():

        pmin = int(max(0, np.nanpercentile(df["price"], 1)))
        pmax = int(np.nanpercentile(df["price"], 99))
        pmax = max(pmax, pmin + 1)

        price_range = st.slider(
            "Price Range ($)",
            min_value=pmin,
            max_value=pmax,
            value=(pmin, pmax)
        )

        filtered = filtered[
            filtered["price"].between(
                price_range[0],
                price_range[1]
            )
            | filtered["price"].isna()
        ]

    if "host_identity_verified" in df.columns:
        values = sorted(
            df["host_identity_verified"].dropna().unique().tolist()
        )

        selected = st.multiselect(
            "Host Verification",
            values,
            default=values
        )

        if selected:
            filtered = filtered[
                filtered["host_identity_verified"].isin(selected)
            ]

    if "instant_bookable" in df.columns:
        values = sorted(
            df["instant_bookable"].dropna().unique().tolist()
        )

        selected = st.multiselect(
            "Instant Booking",
            values,
            default=values
        )

        if selected:
            filtered = filtered[
                filtered["instant_bookable"].isin(selected)
            ]

    st.caption(
        f"Showing {len(filtered):,} of {len(df):,} records"
    )


if filtered.empty:
    st.warning(
        "No listings match the selected filters. "
        "Please change your filter selections."
    )
    st.stop()


# ----------------------------------------------------------
# HORIZONTAL NAVIGATION
# ----------------------------------------------------------

pages = [
    "🗺️ Location & Map",
    "📊 Market Overview",
    "💰 Pricing Analysis",
    "🧑‍💼 Host Analytics",
    "⭐ Reviews & Ratings",
    "📅 Availability",
    "🔎 Data Explorer",
    "🧹 Data Quality"
]

if "active_dashboard_page" not in st.session_state:
    st.session_state.active_dashboard_page = pages[0]

page = st.radio(
    "Dashboard Sections",
    pages,
    horizontal=True,
    label_visibility="collapsed",
    key="active_dashboard_page"
)


# ----------------------------------------------------------
# DASHBOARD HEADER
# ----------------------------------------------------------

st.markdown(f"""
<div class="hero">

    <div class="hero-kicker">
        AIRBNB MARKET INTELLIGENCE
        • {datetime.now().strftime('%d %b %Y')}
    </div>

    <h1>Airbnb Market Intelligence 🏡</h1>

    <p>
        Explore listing locations, pricing trends,
        host performance and guest preferences
        through interactive analytics.
    </p>

</div>
""", unsafe_allow_html=True)

st.caption(
    f"Dataset: {source_name} | "
    f"{len(filtered):,} filtered listings | "
    f"Last updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)


# ----------------------------------------------------------
# COMMON KPI VALUES
# ----------------------------------------------------------

avg_price = (
    filtered["price"].mean()
    if "price" in filtered.columns
    else np.nan
)

host_count = (
    filtered["host_id"].nunique()
    if "host_id" in filtered.columns
    else np.nan
)

reviews_total = (
    filtered["number_of_reviews"].sum()
    if "number_of_reviews" in filtered.columns
    else np.nan
)

avg_availability = (
    filtered["availability_365"].mean()
    if "availability_365" in filtered.columns
    else np.nan
)


# ==========================================================
# PAGE 1: LOCATION & MAP
# ==========================================================

if page == "🗺️ Location & Map":

    section(
        "Location Intelligence",
        "Explore listing density and compare neighbourhood performance.",
        "🗺️"
    )

    metric_row([
        (
            "TOTAL LISTINGS",
            f"{len(filtered):,}",
            "Listings after filters"
        ),
        (
            "AVERAGE PRICE",
            f"${avg_price:,.0f}" if pd.notna(avg_price) else "N/A",
            "Average nightly price"
        ),
        (
            "UNIQUE HOSTS",
            f"{host_count:,.0f}" if pd.notna(host_count) else "N/A",
            "Distinct hosts"
        ),
        (
            "TOTAL REVIEWS",
            f"{reviews_total:,.0f}" if pd.notna(reviews_total) else "N/A",
            "Total reviews"
        )
    ])

    st.markdown("---")

    section(
        "Airbnb Listing Map",
        "Hover over the points to see listing details. Zoom and drag to explore.",
        "📍"
    )

    if "latitude" in filtered.columns and "longitude" in filtered.columns:

        map_df = filtered.dropna(
            subset=["latitude", "longitude"]
        ).copy()

        map_df = map_df[
            map_df["latitude"].between(-90, 90)
            & map_df["longitude"].between(-180, 180)
        ]

        if not map_df.empty:

            if len(map_df) > 12000:
                map_df = map_df.sample(
                    12000,
                    random_state=42
                )

            hover_columns = [
                col for col in [
                    "room_type",
                    "neighbourhood",
                    "price",
                    "number_of_reviews"
                ]
                if col in map_df.columns
            ]

            fig = px.scatter_map(
                map_df,
                lat="latitude",
                lon="longitude",
                color=(
                    "room_type"
                    if "room_type" in map_df.columns
                    else None
                ),
                hover_data=hover_columns,
                zoom=9,
                title="Interactive Airbnb Listing Map",
                map_style="open-street-map",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            make_chart(fig, height=620)

            st.caption(
                f"Showing {len(map_df):,} mapped listings. "
                "Maximum 12,000 points are displayed for performance."
            )

        else:
            st.info("No valid latitude and longitude values found.")

    else:
        st.info(
            "Map requires latitude and longitude columns."
        )

    st.markdown("---")

    section(
        "Neighbourhood Performance",
        "Compare listings and average prices across different areas.",
        "📍"
    )

    col1, col2 = st.columns(2)

    if "neighbourhood_group" in filtered.columns:

        with col1:

            area_count = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            area_count.columns = [
                "Area",
                "Listings"
            ]

            fig = px.bar(
                area_count.sort_values("Listings"),
                x="Listings",
                y="Area",
                orientation="h",
                title="Listings by Neighbourhood Group",
                color="Listings",
                color_continuous_scale="Tealgrn"
            )

            make_chart(fig)

        with col2:

            if "price" in filtered.columns:

                area_price = (
                    filtered.groupby("neighbourhood_group")["price"]
                    .mean()
                    .reset_index()
                )

                area_price.columns = [
                    "Area",
                    "Average Price"
                ]

                fig = px.bar(
                    area_price.sort_values("Average Price"),
                    x="Average Price",
                    y="Area",
                    orientation="h",
                    title="Average Price by Area",
                    color="Average Price",
                    color_continuous_scale="Blues"
                )

                make_chart(fig)

    if (
        "neighbourhood" in filtered.columns
        and "price" in filtered.columns
    ):

        top_areas = (
            filtered.groupby("neighbourhood")
            .agg(
                Listings=("neighbourhood", "size"),
                Average_Price=("price", "mean")
            )
            .sort_values("Listings", ascending=False)
            .head(15)
            .reset_index()
        )

        st.markdown("#### Top 15 Neighbourhoods")
        st.dataframe(
            top_areas,
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# PAGE 2: MARKET OVERVIEW
# ==========================================================

elif page == "📊 Market Overview":

    section(
        "Market Overview",
        "A complete snapshot of the Airbnb market.",
        "📊"
    )

    metric_row([
        (
            "TOTAL LISTINGS",
            f"{len(filtered):,}",
            "Number of listings"
        ),
        (
            "AVERAGE PRICE",
            f"${avg_price:,.0f}" if pd.notna(avg_price) else "N/A",
            "Average nightly price"
        ),
        (
            "UNIQUE HOSTS",
            f"{host_count:,.0f}" if pd.notna(host_count) else "N/A",
            "Distinct hosts"
        ),
        (
            "TOTAL REVIEWS",
            f"{reviews_total:,.0f}" if pd.notna(reviews_total) else "N/A",
            "Total review count"
        ),
        (
            "AVG. AVAILABILITY",
            f"{avg_availability:.0f} days"
            if pd.notna(avg_availability)
            else "N/A",
            "Average available days"
        )
    ])

    st.markdown("---")

    col1, col2 = st.columns(2)

    if "room_type" in filtered.columns:

        with col1:

            room_counts = (
                filtered["room_type"]
                .value_counts()
                .reset_index()
            )

            room_counts.columns = [
                "Room Type",
                "Listings"
            ]

            fig = px.pie(
                room_counts,
                names="Room Type",
                values="Listings",
                hole=0.55,
                title="Listings by Room Type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )

            make_chart(fig)

    if "neighbourhood_group" in filtered.columns:

        with col2:

            area_counts = (
                filtered["neighbourhood_group"]
                .value_counts()
                .head(10)
                .sort_values()
                .reset_index()
            )

            area_counts.columns = [
                "Area",
                "Listings"
            ]

            fig = px.bar(
                area_counts,
                x="Listings",
                y="Area",
                orientation="h",
                title="Top Areas by Listing Count",
                color="Listings",
                color_continuous_scale="Tealgrn"
            )

            make_chart(fig)

    col3, col4 = st.columns(2)

    if "price" in filtered.columns:

        with col3:

            fig = px.histogram(
                filtered.dropna(subset=["price"]),
                x="price",
                nbins=45,
                title="Nightly Price Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            fig.update_xaxes(title="Price ($)")

            make_chart(fig)

    if "number_of_reviews" in filtered.columns:

        with col4:

            fig = px.histogram(
                filtered.dropna(subset=["number_of_reviews"]),
                x="number_of_reviews",
                nbins=40,
                title="Review Count Distribution",
                color_discrete_sequence=[T["accent2"]]
            )

            make_chart(fig)


# ==========================================================
# PAGE 3: PRICING ANALYSIS
# ==========================================================

elif page == "💰 Pricing Analysis":

    section(
        "Pricing Intelligence",
        "Understand price distribution and compare prices across areas and room types.",
        "💰"
    )

    if "price" not in filtered.columns:

        st.warning("Price column was not found in the dataset.")

    else:

        prices = filtered.dropna(subset=["price"])

        metric_row([
            (
                "AVERAGE PRICE",
                f"${prices['price'].mean():,.0f}"
                if len(prices) else "N/A",
                "Average nightly price"
            ),
            (
                "MEDIAN PRICE",
                f"${prices['price'].median():,.0f}"
                if len(prices) else "N/A",
                "Median nightly price"
            ),
            (
                "LOWEST PRICE",
                f"${prices['price'].min():,.0f}"
                if len(prices) else "N/A",
                "Lowest valid price"
            ),
            (
                "HIGHEST PRICE",
                f"${prices['price'].max():,.0f}"
                if len(prices) else "N/A",
                "Highest valid price"
            )
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                prices,
                x="price",
                nbins=55,
                marginal="box",
                title="Nightly Price Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            make_chart(fig)

        with col2:

            if "room_type" in prices.columns:

                fig = px.box(
                    prices,
                    x="room_type",
                    y="price",
                    color="room_type",
                    title="Price by Room Type",
                    points=False
                )

                make_chart(fig)

        if "neighbourhood_group" in prices.columns:

            area_price = (
                prices.groupby("neighbourhood_group")["price"]
                .agg(["mean", "median", "count"])
                .reset_index()
            )

            area_price.columns = [
                "Neighbourhood Group",
                "Average Price",
                "Median Price",
                "Listings"
            ]

            fig = px.bar(
                area_price.sort_values("Average Price"),
                x="Neighbourhood Group",
                y="Average Price",
                title="Average Nightly Price by Area",
                color="Average Price",
                color_continuous_scale="Blues"
            )

            make_chart(fig)

            st.markdown("#### Area-wise Price Summary")

            st.dataframe(
                area_price.sort_values(
                    "Average Price",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )


# ==========================================================
# PAGE 4: HOST ANALYTICS
# ==========================================================

elif page == "🧑‍💼 Host Analytics":

    section(
        "Host Performance",
        "Explore host activity, listing portfolios and verification status.",
        "🧑‍💼"
    )

    if "host_id" not in filtered.columns:

        st.info("Host analysis requires a host_id column.")

    else:

        host_summary = filtered.groupby(
            "host_id",
            dropna=False
        ).agg(
            Listings=("host_id", "size"),
            Average_Price=(
                "price",
                "mean"
            ) if "price" in filtered.columns else (
                "host_id",
                "size"
            ),
            Reviews=(
                "number_of_reviews",
                "sum"
            ) if "number_of_reviews" in filtered.columns else (
                "host_id",
                "size"
            )
        ).reset_index()

        metric_row([
            (
                "UNIQUE HOSTS",
                f"{filtered['host_id'].nunique():,}",
                "Distinct host IDs"
            ),
            (
                "MULTI-LISTING HOSTS",
                f"{(host_summary['Listings'] > 1).sum():,}",
                "Hosts with more than one listing"
            ),
            (
                "TOP HOST LISTINGS",
                f"{host_summary['Listings'].max():,.0f}"
                if len(host_summary) else "N/A",
                "Largest host portfolio"
            )
        ])

        top_hosts = (
            host_summary
            .sort_values("Listings", ascending=False)
            .head(15)
        )

        fig = px.bar(
            top_hosts,
            x="Listings",
            y=top_hosts["host_id"].astype(str),
            orientation="h",
            title="Top 15 Hosts by Number of Listings",
            color="Listings",
            color_continuous_scale="Tealgrn"
        )

        fig.update_yaxes(title="Host ID")

        make_chart(fig, height=500)

        if "host_identity_verified" in filtered.columns:

            col1, col2 = st.columns(2)

            with col1:

                verification = (
                    filtered["host_identity_verified"]
                    .value_counts()
                    .reset_index()
                )

                verification.columns = [
                    "Verification",
                    "Listings"
                ]

                fig = px.pie(
                    verification,
                    names="Verification",
                    values="Listings",
                    hole=0.55,
                    title="Host Verification Split"
                )

                make_chart(fig)

            with col2:

                if "price" in filtered.columns:

                    verification_price = (
                        filtered.groupby("host_identity_verified")["price"]
                        .mean()
                        .reset_index()
                    )

                    fig = px.bar(
                        verification_price,
                        x="host_identity_verified",
                        y="price",
                        title="Average Price by Verification Status",
                        color="host_identity_verified"
                    )

                    make_chart(fig)

        st.markdown("#### Host Listing Summary")

        st.dataframe(
            host_summary.sort_values(
                "Listings",
                ascending=False
            ).head(50),
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# PAGE 5: REVIEWS & RATINGS
# ==========================================================

elif page == "⭐ Reviews & Ratings":

    section(
        "Guest & Review Insights",
        "Explore review activity, listing ratings and guest engagement.",
        "⭐"
    )

    if "number_of_reviews" not in filtered.columns:

        st.info("Review analysis requires a number_of_reviews column.")

    else:

        review_data = filtered.dropna(
            subset=["number_of_reviews"]
        )

        metric_row([
            (
                "TOTAL REVIEWS",
                f"{review_data['number_of_reviews'].sum():,.0f}",
                "Total reviews"
            ),
            (
                "AVG. REVIEWS",
                f"{review_data['number_of_reviews'].mean():.1f}"
                if len(review_data) else "N/A",
                "Average reviews per listing"
            ),
            (
                "LISTINGS WITH REVIEWS",
                f"{(review_data['number_of_reviews'] > 0).sum():,}",
                "Listings with at least one review"
            )
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                review_data,
                x="number_of_reviews",
                nbins=45,
                title="Distribution of Reviews",
                color_discrete_sequence=[T["accent2"]]
            )

            make_chart(fig)

        with col2:

            if "review_rate_number" in filtered.columns:

                rating = (
                    filtered["review_rate_number"]
                    .value_counts()
                    .sort_index()
                    .reset_index()
                )

                rating.columns = [
                    "Rating",
                    "Listings"
                ]

                fig = px.bar(
                    rating,
                    x="Rating",
                    y="Listings",
                    title="Listing Rating Distribution",
                    color="Listings",
                    color_continuous_scale="Sunset"
                )

                make_chart(fig)

        if "room_type" in filtered.columns:

            room_reviews = (
                filtered.groupby("room_type")["number_of_reviews"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                room_reviews,
                x="room_type",
                y="number_of_reviews",
                title="Average Reviews by Room Type",
                color="room_type"
            )

            make_chart(fig)

        if "reviews_per_month" in filtered.columns:

            monthly_reviews = filtered.dropna(
                subset=["reviews_per_month"]
            )

            fig = px.histogram(
                monthly_reviews,
                x="reviews_per_month",
                nbins=35,
                title="Reviews per Month",
                color_discrete_sequence=[T["accent"]]
            )

            make_chart(fig)

        if "last_review" in filtered.columns:

            review_dates = filtered.dropna(
                subset=["last_review"]
            ).copy()

            if not review_dates.empty:

                review_dates["Review Month"] = (
                    review_dates["last_review"].dt.to_period("M").astype(str)
                )

                monthly_count = (
                    review_dates.groupby("Review Month")
                    .size()
                    .reset_index(name="Reviews")
                    .sort_values("Review Month")
                )

                fig = px.line(
                    monthly_count,
                    x="Review Month",
                    y="Reviews",
                    markers=True,
                    title="Review Activity Over Time"
                )

                make_chart(fig)


# ==========================================================
# PAGE 6: AVAILABILITY
# ==========================================================

elif page == "📅 Availability":

    section(
        "Availability & Booking",
        "Understand listing availability and instant booking patterns.",
        "📅"
    )

    if "availability_365" not in filtered.columns:

        st.info("Availability analysis requires availability_365 column.")

    else:

        avail = filtered.dropna(
            subset=["availability_365"]
        )

        metric_row([
            (
                "AVG. AVAILABLE DAYS",
                f"{avail['availability_365'].mean():.0f}"
                if len(avail) else "N/A",
                "Average available days"
            ),
            (
                "AVAILABLE ALL YEAR",
                f"{(avail['availability_365'] >= 365).sum():,}",
                "Listings available for 365 days"
            ),
            (
                "ZERO AVAILABILITY",
                f"{(avail['availability_365'] == 0).sum():,}",
                "Listings with no available days"
            )
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                avail,
                x="availability_365",
                nbins=40,
                title="Availability Days Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            make_chart(fig)

        with col2:

            if "room_type" in avail.columns:

                room_availability = (
                    avail.groupby("room_type")["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    room_availability,
                    x="room_type",
                    y="availability_365",
                    title="Average Availability by Room Type",
                    color="room_type"
                )

                make_chart(fig)

        if "instant_bookable" in filtered.columns:

            instant = (
                filtered["instant_bookable"]
                .value_counts(dropna=False)
                .reset_index()
            )

            instant.columns = [
                "Instant Bookable",
                "Listings"
            ]

            fig = px.pie(
                instant,
                names="Instant Bookable",
                values="Listings",
                hole=0.55,
                title="Instant Booking Availability"
            )

            make_chart(fig)

        if "minimum_nights" in filtered.columns:

            fig = px.histogram(
                filtered.dropna(subset=["minimum_nights"]),
                x="minimum_nights",
                nbins=40,
                title="Minimum Nights Distribution",
                color_discrete_sequence=[T["accent2"]]
            )

            make_chart(fig)


# ==========================================================
# PAGE 7: DATA EXPLORER
# ==========================================================

elif page == "🔎 Data Explorer":

    section(
        "Dataset Explorer",
        "Search, inspect and download your Airbnb listing records.",
        "🔎"
    )

    search_text = st.text_input(
        "🔍 Search Dataset",
        placeholder="Search neighbourhood, room type, host name..."
    )

    view = filtered.copy()

    if search_text:

        text_columns = view.select_dtypes(
            include=["object", "string"]
        ).columns.tolist()

        if text_columns:

            mask = pd.Series(
                False,
                index=view.index
            )

            for col in text_columns:

                mask |= (
                    view[col]
                    .astype("string")
                    .str.contains(
                        search_text,
                        case=False,
                        na=False
                    )
                )

            view = view[mask]

    st.caption(
        f"Search results: {len(view):,} records"
    )

    st.dataframe(
        view.head(5000),
        use_container_width=True,
        height=520
    )

    st.download_button(
        "⬇️ Download Filtered Data CSV",
        data=view.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_filtered_data.csv",
        mime="text/csv",
        use_container_width=True
    )

    with st.expander("📋 View Column Names and Data Types"):

        schema = pd.DataFrame({
            "Column": df.columns,
            "Data Type": [str(dtype) for dtype in df.dtypes]
        })

        st.dataframe(
            schema,
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# PAGE 8: DATA QUALITY
# ==========================================================

elif page == "🧹 Data Quality":

    section(
        "Data Quality & Cleaning Report",
        "Check missing values, duplicate records and dataset structure.",
        "🧹"
    )

    missing = df.isna().sum().reset_index()

    missing.columns = [
        "Column",
        "Missing Values"
    ]

    missing["Missing %"] = (
        missing["Missing Values"] / max(len(df), 1) * 100
    ).round(2)

    duplicate_count = int(df.duplicated().sum())

    metric_row([
        (
            "TOTAL ROWS",
            f"{len(df):,}",
            "Rows in original dataset"
        ),
        (
            "TOTAL COLUMNS",
            f"{df.shape[1]:,}",
            "Columns in dataset"
        ),
        (
            "DUPLICATE ROWS",
            f"{duplicate_count:,}",
            "Exact duplicate records"
        ),
        (
            "MISSING CELLS",
            f"{int(df.isna().sum().sum()):,}",
            "Missing values across columns"
        )
    ])

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            missing.sort_values(
                "Missing %",
                ascending=False
            ).head(20),
            x="Missing %",
            y="Column",
            orientation="h",
            title="Top 20 Columns by Missing Values",
            color="Missing %",
            color_continuous_scale="Reds"
        )

        make_chart(fig, height=520)

    with col2:

        numeric = df.select_dtypes(
            include=np.number
        )

        if numeric.shape[1] >= 2:

            correlation = numeric.corr(
                numeric_only=True
            )

            fig = px.imshow(
                correlation,
                text_auto=".2f",
                aspect="auto",
                title="Numeric Feature Correlation",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1
            )

            make_chart(fig, height=520)

        else:

            st.info(
                "Not enough numeric columns for a correlation heatmap."
            )

    st.markdown("#### Missing Value Summary")

    st.dataframe(
        missing.sort_values(
            "Missing %",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Data Quality Report",
        data=missing.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_data_quality_report.csv",
        mime="text/csv"
    )


# ----------------------------------------------------------
# FOOTER
# ----------------------------------------------------------

st.markdown("---")

st.caption(
    "Airbnb Pro Analytics | Built with Streamlit, Pandas and Plotly"
)
