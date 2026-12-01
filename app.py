import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from io import BytesIO
from datetime import datetime

# ======================================================
# AIRBNB PRO | OPTION 2 - INTERACTIVE LOCATION MAP
# ======================================================

st.set_page_config(
    page_title="Airbnb Pro Analytics",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ======================================================
# 1. THEMES
# ======================================================

THEMES = {
    "Navy Teal": {
        "bg": "#101827",
        "card": "#1B293B",
        "text": "#F1F5F9",
        "muted": "#A8B7C9",
        "accent": "#27C5B5",
        "accent2": "#65A7F3",
        "border": "#304157",
        "plot": "plotly_dark"
    },
    "Ocean Blue": {
        "bg": "#EDF5FC",
        "card": "#FFFFFF",
        "text": "#15324B",
        "muted": "#62788C",
        "accent": "#087EBC",
        "accent2": "#8066D9",
        "border": "#D6E5F2",
        "plot": "plotly_white"
    },
    "Pearl Light": {
        "bg": "#F4F7FB",
        "card": "#FFFFFF",
        "text": "#172B4D",
        "muted": "#64748B",
        "accent": "#159A91",
        "accent2": "#5276D9",
        "border": "#E2E8F0",
        "plot": "plotly_white"
    },
    "Forest Green": {
        "bg": "#F0F7F1",
        "card": "#FFFFFF",
        "text": "#183D2B",
        "muted": "#627768",
        "accent": "#278052",
        "accent2": "#C18A45",
        "border": "#DCE9DF",
        "plot": "plotly_white"
    }
}

# ======================================================
# 2. DATA LOADING
# ======================================================

@st.cache_data(show_spinner=False)
def read_uploaded_file(file_bytes):
    return pd.read_csv(BytesIO(file_bytes), low_memory=False)


@st.cache_data(show_spinner=False)
def read_local_file(path, modified_time):
    return pd.read_csv(path, low_memory=False)


def clean_columns(data):
    data = data.copy()
    data.columns = [
        str(c).strip().lower().replace(" ", "_").replace("-", "_")
        for c in data.columns
    ]
    return data


def numeric_column(data, column):
    if column in data.columns:
        data[column] = pd.to_numeric(
            data[column].astype("string")
            .str.replace("$", "", regex=False)
            .str.replace(",", "", regex=False)
            .str.strip(),
            errors="coerce"
        )
    return data


def fix_area(value):
    if pd.isna(value):
        return "Unknown"

    value = str(value).strip().lower()

    corrections = {
        "brooklin": "Brooklyn",
        "brooklyn": "Brooklyn",
        "manhatan": "Manhattan",
        "manhattan": "Manhattan",
        "statenisland": "Staten Island",
        "staten island": "Staten Island",
        "bronx": "Bronx",
        "queens": "Queens"
    }

    return corrections.get(value, value.title())


def fix_room(value):
    if pd.isna(value):
        return "Unknown"

    value = str(value).strip().lower()

    corrections = {
        "entire home/apt": "Entire home/apt",
        "entire home or apartment": "Entire home/apt",
        "private room": "Private room",
        "shared room": "Shared room",
        "hotel room": "Hotel room"
    }

    return corrections.get(value, value.title())


# ======================================================
# 3. SIDEBAR DESIGN
# ======================================================

with st.sidebar:

    st.markdown("## 🏡 Airbnb Pro")
    st.caption("Location Intelligence Dashboard")

    theme_name = st.selectbox(
        "🎨 Select Theme",
        list(THEMES.keys()),
        index=0
    )

    st.markdown("---")

    st.markdown("### 📂 Upload Dataset")

    uploaded_file = st.file_uploader(
        "Upload Airbnb CSV",
        type=["csv"]
    )

    st.markdown("---")

    pages = [
        "🗺️ Interactive Map",
        "📊 Market Overview",
        "💰 Pricing Analysis",
        "🏘️ Neighbourhood Analysis",
        "🧑‍💼 Host Analytics",
        "⭐ Reviews & Ratings",
        "📅 Availability Analysis",
        "🔎 Dataset Explorer",
        "🧹 Data Quality"
    ]

    st.markdown("### 🧭 Navigation")

    page = st.radio(
        "Select Dashboard Page",
        pages,
        index=0,
        label_visibility="collapsed"
    )

    st.markdown("---")

    if st.button("🔄 Refresh Dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


T = THEMES[theme_name]

# ======================================================
# 4. CUSTOM CSS
# ======================================================

st.markdown(f"""
<style>

.stApp {{
    background: {T['bg']};
    color: {T['text']};
}}

[data-testid="stSidebar"] {{
    background: {T['card']};
    border-right: 1px solid {T['border']};
}}

[data-testid="stSidebar"] * {{
    color: {T['text']};
}}

.block-container {{
    max-width: 1550px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}}

h1, h2, h3, h4 {{
    color: {T['text']} !important;
}}

p, label {{
    color: {T['muted']};
}}

.hero {{
    background: linear-gradient(120deg, {T['card']}, {T['bg']});
    border: 1px solid {T['border']};
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 20px;
}}

.hero-tag {{
    color: {T['accent']};
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 2px;
}}

.hero h1 {{
    font-size: 34px;
    margin: 8px 0;
}}

.hero p {{
    color: {T['muted']};
    margin-bottom: 0;
}}

div[data-testid="stMetric"] {{
    background: {T['card']};
    border: 1px solid {T['border']};
    padding: 17px;
    border-radius: 15px;
}}

div[data-testid="stMetric"] label {{
    color: {T['muted']} !important;
}}

div[data-testid="stMetricValue"] {{
    color: {T['text']} !important;
}}

div[data-testid="stPlotlyChart"] {{
    background: {T['card']};
    border: 1px solid {T['border']};
    border-radius: 15px;
    padding: 8px;
}}

.stButton button, .stDownloadButton button {{
    border-radius: 10px;
    font-weight: 600;
}}

hr {{
    border-color: {T['border']};
}}

</style>
""", unsafe_allow_html=True)

# ======================================================
# 5. LOAD SELECTED CSV
# ======================================================

if uploaded_file is not None:
    try:
        df = read_uploaded_file(uploaded_file.getvalue())
        dataset_name = uploaded_file.name
    except Exception as error:
        st.error(f"CSV loading error: {error}")
        st.stop()

else:
    possible_files = [
        "Airbnb_Open_Data.csv",
        "Airbnb_Open_Data(1).csv",
        "Datasets/Airbnb_Open_Data.csv",
        "../Datasets/Airbnb_Open_Data.csv",
        "Datasets/Airbnb_Open_Data(1).csv"
    ]

    file_path = next(
        (Path(p) for p in possible_files if Path(p).exists()),
        None
    )

    if file_path is None:
        st.markdown("""
        <div class="hero">
            <div class="hero-tag">AIRBNB LOCATION INTELLIGENCE</div>
            <h1>Welcome to Airbnb Pro 🏡</h1>
            <p>Upload your Airbnb CSV using the sidebar to explore the interactive map and analytics.</p>
        </div>
        """, unsafe_allow_html=True)

        st.info("📂 Please upload your Airbnb CSV file from the left sidebar.")
        st.stop()

    try:
        df = read_local_file(
            str(file_path),
            file_path.stat().st_mtime
        )
        dataset_name = file_path.name
    except Exception as error:
        st.error(f"Dataset loading error: {error}")
        st.stop()


if df.empty:
    st.error("The selected CSV contains no records.")
    st.stop()


# ======================================================
# 6. COLUMN STANDARDIZATION
# ======================================================

df = clean_columns(df)

aliases = {
    "neighbourhood_group": [
        "neighbourhood_group", "neighborhood_group", "borough"
    ],
    "neighbourhood": [
        "neighbourhood", "neighborhood", "area"
    ],
    "room_type": [
        "room_type", "property_type"
    ],
    "price": [
        "price", "nightly_price"
    ],
    "host_id": [
        "host_id"
    ],
    "host_identity_verified": [
        "host_identity_verified", "host_verified"
    ],
    "number_of_reviews": [
        "number_of_reviews", "reviews_count"
    ],
    "reviews_per_month": [
        "reviews_per_month"
    ],
    "availability_365": [
        "availability_365", "availability"
    ],
    "latitude": [
        "latitude", "lat"
    ],
    "longitude": [
        "longitude", "long", "lng"
    ],
    "instant_bookable": [
        "instant_bookable"
    ],
    "review_rate_number": [
        "review_rate_number", "review_rating", "rating"
    ],
    "minimum_nights": [
        "minimum_nights", "min_nights"
    ]
}

for standard, alternatives in aliases.items():

    if standard not in df.columns:

        for alternative in alternatives:

            if alternative in df.columns:
                df[standard] = df[alternative]
                break


# Convert numerical fields

for col in [
    "price",
    "service_fee",
    "number_of_reviews",
    "reviews_per_month",
    "availability_365",
    "minimum_nights",
    "latitude",
    "longitude",
    "review_rate_number",
    "calculated_host_listings_count"
]:
    df = numeric_column(df, col)


# Clean category fields

for col in [
    "neighbourhood_group",
    "neighbourhood",
    "room_type",
    "host_identity_verified",
    "instant_bookable"
]:
    if col in df.columns:
        df[col] = (
            df[col].astype("string").str.strip().replace("", pd.NA)
        )


if "neighbourhood_group" in df.columns:
    df["neighbourhood_group"] = df["neighbourhood_group"].apply(fix_area)

if "neighbourhood" in df.columns:
    df["neighbourhood"] = (
        df["neighbourhood"].astype("string").str.strip().str.title()
    )

if "room_type" in df.columns:
    df["room_type"] = df["room_type"].apply(fix_room)

if "price" in df.columns:
    df.loc[df["price"] <= 0, "price"] = np.nan

if "availability_365" in df.columns:
    df.loc[
        ~df["availability_365"].between(0, 365),
        "availability_365"
    ] = np.nan


# ======================================================
# 7. FILTERS
# ======================================================

st.sidebar.markdown("### 🎛️ Filters")

filtered = df.copy()

if "neighbourhood_group" in df.columns:

    options = sorted(df["neighbourhood_group"].dropna().unique())

    selected = st.sidebar.multiselect(
        "📍 Neighbourhood Group",
        options,
        default=options
    )

    if selected:
        filtered = filtered[
            filtered["neighbourhood_group"].isin(selected)
        ]

if "neighbourhood" in filtered.columns:

    options = sorted(filtered["neighbourhood"].dropna().unique())

    selected = st.sidebar.multiselect(
        "🏘️ Neighbourhood",
        options
    )

    if selected:
        filtered = filtered[
            filtered["neighbourhood"].isin(selected)
        ]

if "room_type" in filtered.columns:

    options = sorted(filtered["room_type"].dropna().unique())

    selected = st.sidebar.multiselect(
        "🛏️ Room Type",
        options,
        default=options
    )

    if selected:
        filtered = filtered[
            filtered["room_type"].isin(selected)
        ]

if "price" in filtered.columns and filtered["price"].notna().any():

    low = max(0, int(filtered["price"].min()))
    high = int(filtered["price"].quantile(0.99))

    if high > low:

        price_range = st.sidebar.slider(
            "💵 Price Range ($)",
            low,
            high,
            (low, high)
        )

        filtered = filtered[
            filtered["price"].between(*price_range)
            | filtered["price"].isna()
        ]

if "host_identity_verified" in filtered.columns:

    options = sorted(
        filtered["host_identity_verified"].dropna().unique()
    )

    selected = st.sidebar.multiselect(
        "✅ Host Verification",
        options,
        default=options
    )

    if selected:
        filtered = filtered[
            filtered["host_identity_verified"].isin(selected)
        ]

if "instant_bookable" in filtered.columns:

    options = sorted(
        filtered["instant_bookable"].dropna().unique()
    )

    selected = st.sidebar.multiselect(
        "⚡ Instant Booking",
        options,
        default=options
    )

    if selected:
        filtered = filtered[
            filtered["instant_bookable"].isin(selected)
        ]


st.sidebar.caption(
    f"📊 {len(filtered):,} / {len(df):,} listings selected"
)

if st.sidebar.button("↩️ Reset Filters", use_container_width=True):
    st.rerun()

if filtered.empty:
    st.warning("No listings match your selected filters.")
    st.stop()


# ======================================================
# 8. COMMON FUNCTIONS
# ======================================================

def chart(fig, height=400):

    fig.update_layout(
        template=T["plot"],
        height=height,
        margin=dict(l=20, r=20, t=55, b=20),
        paper_bgcolor=T["card"],
        plot_bgcolor=T["card"],
        font=dict(color=T["text"], family="Arial"),
        title_font=dict(size=17, color=T["text"]),
        legend_title_text=""
    )

    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor=T["border"])

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displaylogo": False}
    )


def section(title, description):
    st.markdown(f"### {title}")
    st.caption(description)


def metrics(items):

    cols = st.columns(len(items))

    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


def common_metrics(data):

    price = (
        data["price"].mean()
        if "price" in data.columns else np.nan
    )

    hosts = (
        data["host_id"].nunique()
        if "host_id" in data.columns else np.nan
    )

    reviews = (
        data["number_of_reviews"].sum()
        if "number_of_reviews" in data.columns else np.nan
    )

    availability = (
        data["availability_365"].mean()
        if "availability_365" in data.columns else np.nan
    )

    metrics([
        ("TOTAL LISTINGS", f"{len(data):,}", "Selected listings"),
        ("AVERAGE PRICE", f"${price:,.0f}" if pd.notna(price) else "N/A", "Average nightly price"),
        ("UNIQUE HOSTS", f"{hosts:,.0f}" if pd.notna(hosts) else "N/A", "Distinct hosts"),
        ("TOTAL REVIEWS", f"{reviews:,.0f}" if pd.notna(reviews) else "N/A", "Total reviews"),
        ("AVG. AVAILABILITY", f"{availability:.0f} days" if pd.notna(availability) else "N/A", "Average availability")
    ])


# ======================================================
# 9. HEADER
# ======================================================

st.markdown(f"""
<div class="hero">
    <div class="hero-tag">AIRBNB MARKET INTELLIGENCE</div>
    <h1>Airbnb Pro Analytics 🏡</h1>
    <p>Explore property locations, pricing trends, neighbourhood performance and guest insights.</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"📁 {dataset_name}  |  "
    f"📊 {len(filtered):,} selected listings  |  "
    f"🕒 {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)


# ======================================================
# 10. OPTION 2 HOMEPAGE - INTERACTIVE MAP
# ======================================================

if page == "🗺️ Interactive Map":

    section(
        "📌 Market Snapshot",
        "Key Airbnb market indicators based on your selected filters."
    )

    common_metrics(filtered)

    st.markdown("---")

    section(
        "🗺️ Interactive Airbnb Property Map",
        "Explore individual listings. Hover over markers to view property information."
    )

    if "latitude" not in filtered.columns or "longitude" not in filtered.columns:

        st.warning(
            "Map requires latitude and longitude columns. "
            "Please check your uploaded CSV."
        )

    else:

        map_data = filtered.dropna(
            subset=["latitude", "longitude"]
        ).copy()

        map_data = map_data[
            map_data["latitude"].between(-90, 90)
            & map_data["longitude"].between(-180, 180)
        ]

        if map_data.empty:

            st.warning("No valid coordinates found in the selected listings.")

        else:

            if len(map_data) > 12000:
                map_data = map_data.sample(12000, random_state=42)

            hover_fields = [
                c for c in [
                    "name",
                    "host_name",
                    "neighbourhood",
                    "neighbourhood_group",
                    "room_type",
                    "price",
                    "number_of_reviews",
                    "availability_365"
                ]
                if c in map_data.columns
            ]

            fig = px.scatter_mapbox(
                map_data,
                lat="latitude",
                lon="longitude",
                color="room_type" if "room_type" in map_data.columns else None,
                hover_name="name" if "name" in map_data.columns else None,
                hover_data=hover_fields,
                zoom=9,
                height=620,
                mapbox_style="open-street-map",
                title="Property Locations by Room Type",
                color_discrete_sequence=[
                    "#20C9B5",
                    "#5799F5",
                    "#B18BEA",
                    "#F2AA57"
                ]
            )

            fig.update_traces(
                marker=dict(size=8, opacity=0.8)
            )

            chart(fig, 640)

            st.caption(
                f"Showing {len(map_data):,} map points. "
                "Large datasets are sampled to keep the map responsive."
            )

    st.markdown("---")

    section(
        "📊 Supporting Market Analysis",
        "Explore listing types, neighbourhood concentration and pricing patterns."
    )

    col1, col2 = st.columns(2)

    if "room_type" in filtered.columns:

        with col1:

            room = filtered["room_type"].value_counts().reset_index()
            room.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room,
                names="Room Type",
                values="Listings",
                hole=0.55,
                title="Property Distribution by Room Type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            chart(fig)

    if "neighbourhood_group" in filtered.columns:

        with col2:

            area = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            area.columns = ["Neighbourhood", "Listings"]

            fig = px.bar(
                area,
                x="Listings",
                y="Neighbourhood",
                orientation="h",
                title="Listings by Neighbourhood",
                color="Listings",
                color_continuous_scale="Tealgrn"
            )

            chart(fig)

    if "price" in filtered.columns:

        fig = px.histogram(
            filtered.dropna(subset=["price"]),
            x="price",
            nbins=45,
            title="Nightly Price Distribution",
            color_discrete_sequence=[T["accent"]]
        )

        chart(fig)


# ======================================================
# 11. MARKET OVERVIEW
# ======================================================

elif page == "📊 Market Overview":

    section(
        "📊 Executive Market Overview",
        "A detailed overview of the selected Airbnb listings."
    )

    common_metrics(filtered)

    col1, col2 = st.columns(2)

    if "room_type" in filtered.columns:

        with col1:

            data = filtered["room_type"].value_counts().reset_index()
            data.columns = ["Room Type", "Listings"]

            fig = px.pie(
                data,
                names="Room Type",
                values="Listings",
                hole=0.55,
                title="Room Type Distribution"
            )

            chart(fig)

    if "neighbourhood_group" in filtered.columns:

        with col2:

            data = filtered["neighbourhood_group"].value_counts().reset_index()
            data.columns = ["Area", "Listings"]

            fig = px.bar(
                data,
                x="Area",
                y="Listings",
                title="Listings by Neighbourhood Group",
                color="Listings",
                color_continuous_scale="Tealgrn"
            )

            chart(fig)


# ======================================================
# 12. PRICING ANALYSIS
# ======================================================

elif page == "💰 Pricing Analysis":

    section(
        "💰 Pricing Intelligence",
        "Compare nightly prices across property types and locations."
    )

    if "price" not in filtered.columns:

        st.warning("Price column not found.")

    else:

        data = filtered.dropna(subset=["price"])

        metrics([
            ("AVERAGE PRICE", f"${data['price'].mean():,.0f}", "Mean price"),
            ("MEDIAN PRICE", f"${data['price'].median():,.0f}", "Median price"),
            ("MINIMUM PRICE", f"${data['price'].min():,.0f}", "Lowest valid price"),
            ("MAXIMUM PRICE", f"${data['price'].max():,.0f}", "Highest valid price")
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                data,
                x="price",
                nbins=50,
                marginal="box",
                title="Price Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            chart(fig)

        with col2:

            if "room_type" in data.columns:

                fig = px.box(
                    data,
                    x="room_type",
                    y="price",
                    color="room_type",
                    title="Price by Room Type",
                    points=False
                )

                chart(fig)

        if "neighbourhood_group" in data.columns:

            area_price = (
                data.groupby("neighbourhood_group")["price"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                area_price,
                x="neighbourhood_group",
                y="price",
                title="Average Price by Neighbourhood",
                color="price",
                color_continuous_scale="Blues"
            )

            chart(fig)


# ======================================================
# 13. NEIGHBOURHOOD ANALYSIS
# ======================================================

elif page == "🏘️ Neighbourhood Analysis":

    section(
        "🏘️ Neighbourhood Analysis",
        "Compare listing concentration and pricing across neighbourhoods."
    )

    if "neighbourhood" in filtered.columns:

        top = (
            filtered["neighbourhood"]
            .value_counts()
            .head(15)
            .reset_index()
        )

        top.columns = ["Neighbourhood", "Listings"]

        fig = px.bar(
            top,
            x="Neighbourhood",
            y="Listings",
            title="Top 15 Neighbourhoods by Listings",
            color="Listings",
            color_continuous_scale="Tealgrn"
        )

        chart(fig)

        if "price" in filtered.columns:

            area_price = (
                filtered.groupby("neighbourhood")["price"]
                .mean()
                .sort_values(ascending=False)
                .head(15)
                .reset_index()
            )

            fig = px.bar(
                area_price,
                x="price",
                y="neighbourhood",
                orientation="h",
                title="Top Neighbourhoods by Average Price",
                color="price",
                color_continuous_scale="Blues"
            )

            chart(fig)

    else:

        st.info("Neighbourhood column not available.")


# ======================================================
# 14. HOST ANALYTICS
# ======================================================

elif page == "🧑‍💼 Host Analytics":

    section(
        "🧑‍💼 Host Performance",
        "Understand host activity and listing portfolios."
    )

    if "host_id" in filtered.columns:

        hosts = (
            filtered.groupby("host_id")
            .size()
            .reset_index(name="Listings")
        )

        top_hosts = (
            hosts.sort_values("Listings", ascending=False)
            .head(15)
        )

        fig = px.bar(
            top_hosts,
            x="Listings",
            y=top_hosts["host_id"].astype(str),
            orientation="h",
            title="Top 15 Hosts by Listing Count",
            color="Listings",
            color_continuous_scale="Tealgrn"
        )

        chart(fig, 500)

        metrics([
            ("UNIQUE HOSTS", f"{filtered['host_id'].nunique():,}", "Distinct hosts"),
            ("MULTI-LISTING HOSTS", f"{(hosts['Listings'] > 1).sum():,}", "Hosts with multiple listings"),
            ("LARGEST PORTFOLIO", f"{hosts['Listings'].max():,}", "Maximum listings by one host")
        ])

        st.dataframe(
            top_hosts,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("Host ID column not available.")


# ======================================================
# 15. REVIEWS & RATINGS
# ======================================================

elif page == "⭐ Reviews & Ratings":

    section(
        "⭐ Guest Reviews & Ratings",
        "Understand guest engagement and listing review patterns."
    )

    if "number_of_reviews" in filtered.columns:

        data = filtered.dropna(subset=["number_of_reviews"])

        metrics([
            ("TOTAL REVIEWS", f"{data['number_of_reviews'].sum():,.0f}", "Total reviews"),
            ("AVERAGE REVIEWS", f"{data['number_of_reviews'].mean():.1f}", "Mean reviews"),
            ("LISTINGS WITH REVIEWS", f"{(data['number_of_reviews'] > 0).sum():,}", "Listings with reviews")
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                data,
                x="number_of_reviews",
                nbins=40,
                title="Review Count Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            chart(fig)

        with col2:

            if "review_rate_number" in filtered.columns:

                rating = (
                    filtered["review_rate_number"]
                    .value_counts()
                    .sort_index()
                    .reset_index()
                )

                rating.columns = ["Rating", "Listings"]

                fig = px.bar(
                    rating,
                    x="Rating",
                    y="Listings",
                    title="Rating Distribution",
                    color="Listings"
                )

                chart(fig)

    else:

        st.info("Review count column not available.")


# ======================================================
# 16. AVAILABILITY ANALYSIS
# ======================================================

elif page == "📅 Availability Analysis":

    section(
        "📅 Availability Analysis",
        "Explore available days and instant booking patterns."
    )

    if "availability_365" in filtered.columns:

        data = filtered.dropna(subset=["availability_365"])

        metrics([
            ("AVERAGE DAYS", f"{data['availability_365'].mean():.0f}", "Mean available days"),
            ("FULL YEAR", f"{(data['availability_365'] >= 365).sum():,}", "Available all year"),
            ("NO AVAILABILITY", f"{(data['availability_365'] == 0).sum():,}", "Zero availability")
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                data,
                x="availability_365",
                nbins=40,
                title="Availability Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            chart(fig)

        with col2:

            if "room_type" in data.columns:

                room = (
                    data.groupby("room_type")["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    room,
                    x="room_type",
                    y="availability_365",
                    title="Availability by Room Type",
                    color="room_type"
                )

                chart(fig)

    else:

        st.info("Availability column not available.")


# ======================================================
# 17. DATASET EXPLORER
# ======================================================

elif page == "🔎 Dataset Explorer":

    section(
        "🔎 Dataset Explorer",
        "Search, preview and download your selected Airbnb records."
    )

    search = st.text_input(
        "🔍 Search listings",
        placeholder="Enter a neighbourhood, room type or host..."
    )

    data = filtered.copy()

    if search:

        text_cols = data.select_dtypes(
            include=["object", "string"]
        ).columns

        mask = pd.Series(False, index=data.index)

        for col in text_cols:

            mask |= data[col].astype("string").str.contains(
                search,
                case=False,
                na=False
            )

        data = data[mask]

    st.caption(f"Showing {len(data):,} matching records")

    st.dataframe(
        data.head(5000),
        use_container_width=True,
        height=500
    )

    st.download_button(
        "⬇️ Download Filtered CSV",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_filtered_data.csv",
        mime="text/csv"
    )


# ======================================================
# 18. DATA QUALITY
# ======================================================

elif page == "🧹 Data Quality":

    section(
        "🧹 Data Quality Report",
        "Review missing values, duplicates and numerical relationships."
    )

    missing = df.isnull().sum().reset_index()

    missing.columns = ["Column", "Missing Values"]

    missing["Missing Percentage"] = (
        missing["Missing Values"] / len(df) * 100
    ).round(2)

    metrics([
        ("TOTAL ROWS", f"{len(df):,}", "Dataset rows"),
        ("TOTAL COLUMNS", f"{df.shape[1]:,}", "Dataset columns"),
        ("DUPLICATES", f"{df.duplicated().sum():,}", "Exact duplicate rows"),
        ("MISSING CELLS", f"{df.isnull().sum().sum():,}", "Missing values")
    ])

    col1, col2 = st.columns(2)

    with col1:

        fig = px.bar(
            missing.sort_values(
                "Missing Percentage",
                ascending=False
            ).head(20),
            x="Missing Percentage",
            y="Column",
            orientation="h",
            title="Missing Values by Column",
            color="Missing Percentage",
            color_continuous_scale="Reds"
        )

        chart(fig, 500)

    with col2:

        numeric = df.select_dtypes(include=np.number)

        if numeric.shape[1] >= 2:

            fig = px.imshow(
                numeric.corr(),
                text_auto=".2f",
                aspect="auto",
                title="Correlation Heatmap",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1
            )

            chart(fig, 500)

        else:

            st.info("Not enough numeric columns for correlation.")

    st.dataframe(
        missing.sort_values(
            "Missing Percentage",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Quality Report",
        data=missing.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_quality_report.csv",
        mime="text/csv"
    )


# ======================================================
# 19. FOOTER
# ======================================================

st.markdown("---")

st.markdown(
    f"""
    <div style="text-align:center; color:{T['muted']}; padding:12px;">
        🏡 <b>Airbnb Pro Analytics</b><br>
        Interactive Location Intelligence Dashboard<br>
        Built with Streamlit, Pandas, NumPy and Plotly
    </div>
    """,
    unsafe_allow_html=True
)
