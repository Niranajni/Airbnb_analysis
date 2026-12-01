import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from datetime import datetime
from io import BytesIO

# =====================================================
# AIRBNB PRO ANALYTICS DASHBOARD
# Run: streamlit run app.py
# =====================================================

st.set_page_config(
    page_title="Airbnb Pro Analytics",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 1. THEMES
# =====================================================

THEMES = {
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
    "Midnight Dark": {
        "bg": "#111827",
        "card": "#1F2937",
        "text": "#F8FAFC",
        "muted": "#B6C2D2",
        "accent": "#36C9B5",
        "accent2": "#9A9DF5",
        "border": "#374151",
        "plot": "plotly_dark"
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

# =====================================================
# 2. SIDEBAR
# =====================================================

with st.sidebar:

    st.markdown("## 🏡 Airbnb Pro")
    st.caption("Professional Market Analytics")

    theme_name = st.selectbox(
        "🎨 Choose Dashboard Theme",
        list(THEMES.keys())
    )

    st.markdown("---")

    st.markdown("### 📂 Upload Dataset")

    uploaded_file = st.file_uploader(
        "Upload Airbnb CSV File",
        type=["csv"]
    )

    st.markdown("---")

    pages = [
        "🏠 Executive Overview",
        "🗺️ Location & Map",
        "💰 Pricing Analysis",
        "🧑‍💼 Host Analytics",
        "⭐ Guest & Reviews",
        "📅 Availability Analysis",
        "🔎 Dataset Explorer",
        "🧹 Data Quality"
    ]

    st.markdown("### 🧭 Dashboard Navigation")

    page = st.radio(
        "Select Page",
        pages,
        label_visibility="collapsed"
    )

    st.markdown("---")

    if st.button("🔄 Refresh Dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


T = THEMES[theme_name]

# =====================================================
# 3. CUSTOM CSS
# =====================================================

st.markdown(f"""
<style>

.stApp {{
    background-color: {T['bg']};
    color: {T['text']};
}}

[data-testid="stSidebar"] {{
    background-color: {T['card']};
    border-right: 1px solid {T['border']};
}}

[data-testid="stSidebar"] * {{
    color: {T['text']};
}}

.block-container {{
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}}

h1, h2, h3, h4 {{
    color: {T['text']} !important;
}}

p, label {{
    color: {T['muted']};
}}

div[data-testid="stMetric"] {{
    background: {T['card']};
    border: 1px solid {T['border']};
    padding: 18px;
    border-radius: 15px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.04);
}}

div[data-testid="stMetric"] label {{
    color: {T['muted']} !important;
    font-size: 13px;
}}

div[data-testid="stMetricValue"] {{
    color: {T['text']} !important;
}}

.hero {{
    background: {T['card']};
    border: 1px solid {T['border']};
    border-radius: 20px;
    padding: 28px 32px;
    margin-bottom: 22px;
}}

.hero-tag {{
    color: {T['accent']};
    font-weight: bold;
    font-size: 12px;
    letter-spacing: 2px;
}}

.hero h1 {{
    font-size: 34px;
    margin-top: 8px;
    margin-bottom: 8px;
}}

.hero p {{
    color: {T['muted']};
    font-size: 15px;
}}

div[data-testid="stPlotlyChart"] {{
    background: {T['card']};
    border: 1px solid {T['border']};
    border-radius: 15px;
    padding: 8px;
}}

.stButton button,
.stDownloadButton button {{
    border-radius: 10px;
    font-weight: 600;
}}

hr {{
    border-color: {T['border']};
}}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def clean_column_names(data):

    data = data.copy()

    data.columns = [
        str(col).strip().lower().replace(" ", "_").replace("-", "_")
        for col in data.columns
    ]

    return data


def convert_numeric(data, columns):

    for col in columns:

        if col in data.columns:

            data[col] = pd.to_numeric(
                data[col]
                .astype("string")
                .str.replace("$", "", regex=False)
                .str.replace(",", "", regex=False)
                .str.strip(),
                errors="coerce"
            )

    return data


def standardize_area(value):

    if pd.isna(value):
        return "Unknown"

    value = str(value).strip().lower()

    corrections = {
        "brooklin": "Brooklyn",
        "brooklyn": "Brooklyn",
        "manhatan": "Manhattan",
        "manhattan": "Manhattan",
        "bronx": "Bronx",
        "queens": "Queens",
        "staten island": "Staten Island",
        "statenisland": "Staten Island"
    }

    return corrections.get(value, value.title())


def standardize_room(value):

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


def make_chart(fig, height=400):

    fig.update_layout(
        template=T["plot"],
        height=height,
        margin=dict(l=20, r=20, t=55, b=20),
        paper_bgcolor=T["card"],
        plot_bgcolor=T["card"],
        font=dict(
            family="Arial",
            color=T["text"]
        ),
        title_font=dict(
            size=17,
            color=T["text"]
        ),
        legend_title_text=""
    )

    fig.update_xaxes(showgrid=False)

    fig.update_yaxes(
        gridcolor=T["border"],
        zeroline=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displaylogo": False}
    )


def heading(title, subtitle):

    st.markdown(f"### {title}")

    st.caption(subtitle)


def show_metrics(items):

    columns = st.columns(len(items))

    for col, item in zip(columns, items):

        label, value, help_text = item

        col.metric(
            label,
            value,
            help=help_text
        )


# =====================================================
# 5. LOAD DATASET
# =====================================================

@st.cache_data(show_spinner=False)
def load_uploaded_csv(file_bytes):

    return pd.read_csv(
        BytesIO(file_bytes),
        low_memory=False
    )


@st.cache_data(show_spinner=False)
def load_local_csv(path, modified_time):

    return pd.read_csv(
        path,
        low_memory=False
    )


if uploaded_file is not None:

    try:

        df = load_uploaded_csv(
            uploaded_file.getvalue()
        )

        dataset_name = uploaded_file.name

    except Exception as error:

        st.error(f"Unable to read uploaded CSV: {error}")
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
        (Path(file) for file in possible_files if Path(file).exists()),
        None
    )

    if file_path is None:

        st.markdown("""
        <div class="hero">
            <div class="hero-tag">AIRBNB MARKET INTELLIGENCE</div>
            <h1>Welcome to Airbnb Pro Analytics 🏡</h1>
            <p>
                Upload your Airbnb dataset from the left sidebar
                to explore listings, prices, hosts, reviews and locations.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.info(
            "📂 Please upload your Airbnb CSV file using the left sidebar."
        )

        st.stop()

    try:

        df = load_local_csv(
            str(file_path),
            file_path.stat().st_mtime
        )

        dataset_name = file_path.name

    except Exception as error:

        st.error(f"Unable to load dataset: {error}")
        st.stop()


if df.empty:

    st.error("The uploaded dataset is empty.")
    st.stop()


# =====================================================
# 6. CLEAN AND STANDARDIZE DATA
# =====================================================

df = clean_column_names(df)

# Common Airbnb column variations

column_aliases = {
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
    "minimum_nights": [
        "minimum_nights",
        "min_nights"
    ]
}

for standard_name, alternatives in column_aliases.items():

    if standard_name not in df.columns:

        for alternative in alternatives:

            if alternative in df.columns:

                df[standard_name] = df[alternative]
                break


# Convert numeric columns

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

df = convert_numeric(df, numeric_columns)


# Clean categorical columns

for col in [
    "neighbourhood_group",
    "neighbourhood",
    "room_type",
    "host_identity_verified",
    "instant_bookable"
]:

    if col in df.columns:

        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )


if "neighbourhood_group" in df.columns:

    df["neighbourhood_group"] = (
        df["neighbourhood_group"].apply(standardize_area)
    )


if "neighbourhood" in df.columns:

    df["neighbourhood"] = (
        df["neighbourhood"].astype("string").str.strip().str.title()
    )


if "room_type" in df.columns:

    df["room_type"] = df["room_type"].apply(standardize_room)


if "last_review" in df.columns:

    df["last_review"] = pd.to_datetime(
        df["last_review"],
        errors="coerce"
    )


# Remove invalid price values from price analysis

if "price" in df.columns:

    df.loc[df["price"] <= 0, "price"] = np.nan


if "availability_365" in df.columns:

    df.loc[
        ~df["availability_365"].between(0, 365),
        "availability_365"
    ] = np.nan


# =====================================================
# 7. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎛️ Dashboard Filters")

filtered = df.copy()

if "neighbourhood_group" in filtered.columns:

    area_options = sorted(
        filtered["neighbourhood_group"].dropna().unique().tolist()
    )

    selected_areas = st.sidebar.multiselect(
        "📍 Neighbourhood Group",
        area_options,
        default=area_options
    )

    if selected_areas:

        filtered = filtered[
            filtered["neighbourhood_group"].isin(selected_areas)
        ]


if "neighbourhood" in filtered.columns:

    neighbourhood_options = sorted(
        filtered["neighbourhood"].dropna().unique().tolist()
    )

    selected_neighbourhoods = st.sidebar.multiselect(
        "🏘️ Neighbourhood",
        neighbourhood_options
    )

    if selected_neighbourhoods:

        filtered = filtered[
            filtered["neighbourhood"].isin(selected_neighbourhoods)
        ]


if "room_type" in filtered.columns:

    room_options = sorted(
        filtered["room_type"].dropna().unique().tolist()
    )

    selected_rooms = st.sidebar.multiselect(
        "🛏️ Room Type",
        room_options,
        default=room_options
    )

    if selected_rooms:

        filtered = filtered[
            filtered["room_type"].isin(selected_rooms)
        ]


if "price" in filtered.columns and filtered["price"].notna().any():

    minimum_price = int(max(0, filtered["price"].min()))
    maximum_price = int(filtered["price"].quantile(0.99))

    if maximum_price > minimum_price:

        selected_price = st.sidebar.slider(
            "💵 Price Range ($)",
            minimum_price,
            maximum_price,
            (minimum_price, maximum_price)
        )

        filtered = filtered[
            filtered["price"].between(
                selected_price[0],
                selected_price[1]
            )
            | filtered["price"].isna()
        ]


if "host_identity_verified" in filtered.columns:

    verification_options = sorted(
        filtered["host_identity_verified"].dropna().unique().tolist()
    )

    selected_verification = st.sidebar.multiselect(
        "✅ Host Verification",
        verification_options,
        default=verification_options
    )

    if selected_verification:

        filtered = filtered[
            filtered["host_identity_verified"].isin(selected_verification)
        ]


if "instant_bookable" in filtered.columns:

    booking_options = sorted(
        filtered["instant_bookable"].dropna().unique().tolist()
    )

    selected_booking = st.sidebar.multiselect(
        "⚡ Instant Booking",
        booking_options,
        default=booking_options
    )

    if selected_booking:

        filtered = filtered[
            filtered["instant_bookable"].isin(selected_booking)
        ]


st.sidebar.caption(
    f"Showing {len(filtered):,} of {len(df):,} listings"
)

if st.sidebar.button("↩️ Reset Filters", use_container_width=True):

    st.rerun()


if filtered.empty:

    st.warning(
        "No listings match your selected filters. Please reset or change filters."
    )

    st.stop()


# =====================================================
# 8. DASHBOARD HEADER
# =====================================================

st.markdown(f"""
<div class="hero">

    <div class="hero-tag">
        AIRBNB MARKET INTELLIGENCE
    </div>

    <h1>Airbnb Analytics Dashboard 🏡</h1>

    <p>
        Discover market trends, property distribution,
        pricing patterns, host performance and guest insights.
    </p>

</div>
""", unsafe_allow_html=True)


st.caption(
    f"📁 Dataset: {dataset_name}  |  "
    f"📊 Showing {len(filtered):,} of {len(df):,} listings  |  "
    f"🕒 Updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)


# Common metrics

average_price = (
    filtered["price"].mean()
    if "price" in filtered.columns else np.nan
)

unique_hosts = (
    filtered["host_id"].nunique()
    if "host_id" in filtered.columns else np.nan
)

total_reviews = (
    filtered["number_of_reviews"].sum()
    if "number_of_reviews" in filtered.columns else np.nan
)

average_availability = (
    filtered["availability_365"].mean()
    if "availability_365" in filtered.columns else np.nan
)


# =====================================================
# 9. EXECUTIVE OVERVIEW
# =====================================================

if page == "🏠 Executive Overview":

    heading(
        "📌 Executive Summary",
        "A quick snapshot of your selected Airbnb listings and market indicators."
    )

    show_metrics([
        (
            "TOTAL LISTINGS",
            f"{len(filtered):,}",
            "Total selected listings"
        ),
        (
            "AVERAGE PRICE",
            f"${average_price:,.0f}" if pd.notna(average_price) else "N/A",
            "Average nightly price"
        ),
        (
            "UNIQUE HOSTS",
            f"{unique_hosts:,.0f}" if pd.notna(unique_hosts) else "N/A",
            "Distinct hosts"
        ),
        (
            "TOTAL REVIEWS",
            f"{total_reviews:,.0f}" if pd.notna(total_reviews) else "N/A",
            "Total reviews"
        ),
        (
            "AVG. AVAILABILITY",
            f"{average_availability:.0f} days"
            if pd.notna(average_availability) else "N/A",
            "Average available days"
        )
    ])

    st.markdown("---")

    heading(
        "📊 Executive Overview",
        "Understand listing distribution and the main Airbnb market patterns."
    )

    col1, col2 = st.columns(2)

    if "room_type" in filtered.columns:

        with col1:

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
                title="Listings by Room Type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent"
            )

            make_chart(fig)


    if "neighbourhood_group" in filtered.columns:

        with col2:

            area_data = (
                filtered["neighbourhood_group"]
                .value_counts()
                .head(10)
                .reset_index()
            )

            area_data.columns = ["Area", "Listings"]

            fig = px.bar(
                area_data,
                x="Listings",
                y="Area",
                orientation="h",
                title="Listings by Neighbourhood Group",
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
                title="Price Distribution",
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
                title="Review Distribution",
                color_discrete_sequence=[T["accent2"]]
            )

            make_chart(fig)


# =====================================================
# 10. LOCATION & MAP
# =====================================================

elif page == "🗺️ Location & Map":

    heading(
        "🗺️ Location Intelligence",
        "Explore listing concentration, neighbourhood performance and property locations."
    )

    if "neighbourhood_group" in filtered.columns:

        col1, col2 = st.columns(2)

        with col1:

            area = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            area.columns = ["Area", "Listings"]

            fig = px.bar(
                area,
                x="Area",
                y="Listings",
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

                area_price.columns = ["Area", "Average Price"]

                fig = px.bar(
                    area_price.sort_values("Average Price"),
                    x="Average Price",
                    y="Area",
                    orientation="h",
                    title="Average Price by Neighbourhood Group",
                    color="Average Price",
                    color_continuous_scale="Blues"
                )

                make_chart(fig)


    if "latitude" in filtered.columns and "longitude" in filtered.columns:

        map_data = filtered.dropna(
            subset=["latitude", "longitude"]
        ).copy()

        map_data = map_data[
            map_data["latitude"].between(-90, 90)
            & map_data["longitude"].between(-180, 180)
        ]

        if not map_data.empty:

            if len(map_data) > 12000:

                map_data = map_data.sample(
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
                if col in map_data.columns
            ]

            fig = px.scatter_mapbox(
                map_data,
                lat="latitude",
                lon="longitude",
                color="room_type" if "room_type" in map_data.columns else None,
                hover_data=hover_columns,
                zoom=9,
                height=600,
                title="Airbnb Property Location Map",
                mapbox_style="open-street-map",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            make_chart(fig, 620)

            st.caption(
                "Map displays up to 12,000 listings for better performance."
            )

        else:

            st.info("No valid latitude and longitude records are available.")

    else:

        st.warning(
            "Your dataset needs latitude and longitude columns to display the map."
        )


# =====================================================
# 11. PRICING ANALYSIS
# =====================================================

elif page == "💰 Pricing Analysis":

    heading(
        "💰 Pricing Intelligence",
        "Analyse price distribution, expensive locations and room-type pricing."
    )

    if "price" not in filtered.columns:

        st.warning("Price column was not found in the dataset.")

    else:

        price_data = filtered.dropna(subset=["price"])

        show_metrics([
            (
                "AVERAGE PRICE",
                f"${price_data['price'].mean():,.0f}" if len(price_data) else "N/A",
                "Mean nightly price"
            ),
            (
                "MEDIAN PRICE",
                f"${price_data['price'].median():,.0f}" if len(price_data) else "N/A",
                "Median nightly price"
            ),
            (
                "LOWEST PRICE",
                f"${price_data['price'].min():,.0f}" if len(price_data) else "N/A",
                "Lowest valid price"
            ),
            (
                "HIGHEST PRICE",
                f"${price_data['price'].max():,.0f}" if len(price_data) else "N/A",
                "Highest valid price"
            )
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                price_data,
                x="price",
                nbins=50,
                marginal="box",
                title="Nightly Price Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            make_chart(fig)

        with col2:

            if "room_type" in price_data.columns:

                fig = px.box(
                    price_data,
                    x="room_type",
                    y="price",
                    color="room_type",
                    title="Price Comparison by Room Type",
                    points=False
                )

                make_chart(fig)


        if "neighbourhood_group" in price_data.columns:

            area_price = (
                price_data.groupby("neighbourhood_group")["price"]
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
                color="Average Price",
                title="Average Price by Area",
                color_continuous_scale="Blues"
            )

            make_chart(fig)

            st.markdown("#### 📋 Area-wise Price Summary")

            st.dataframe(
                area_price.sort_values(
                    "Average Price",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )


# =====================================================
# 12. HOST ANALYTICS
# =====================================================

elif page == "🧑‍💼 Host Analytics":

    heading(
        "🧑‍💼 Host Performance",
        "Explore host portfolios, listing counts and verification status."
    )

    if "host_id" not in filtered.columns:

        st.warning("Host ID column was not found.")

    else:

        host_summary = filtered.groupby("host_id").size().reset_index(
            name="Listings"
        )

        show_metrics([
            (
                "UNIQUE HOSTS",
                f"{filtered['host_id'].nunique():,}",
                "Distinct host IDs"
            ),
            (
                "MULTI-LISTING HOSTS",
                f"{(host_summary['Listings'] > 1).sum():,}",
                "Hosts with multiple listings"
            ),
            (
                "MAX LISTINGS",
                f"{host_summary['Listings'].max():,.0f}",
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
            title="Top 15 Hosts by Listing Count",
            color="Listings",
            color_continuous_scale="Tealgrn"
        )

        fig.update_yaxes(title="Host ID")

        make_chart(fig, 500)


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
                    title="Host Verification Status"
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


        st.markdown("#### 📋 Host Listing Summary")

        st.dataframe(
            host_summary.sort_values(
                "Listings",
                ascending=False
            ).head(50),
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# 13. GUEST & REVIEW INSIGHTS
# =====================================================

elif page == "⭐ Guest & Reviews":

    heading(
        "⭐ Guest & Review Insights",
        "Understand review activity, guest engagement and listing ratings."
    )

    if "number_of_reviews" not in filtered.columns:

        st.warning("Number of reviews column was not found.")

    else:

        review_data = filtered.dropna(
            subset=["number_of_reviews"]
        )

        show_metrics([
            (
                "TOTAL REVIEWS",
                f"{review_data['number_of_reviews'].sum():,.0f}",
                "Total reviews"
            ),
            (
                "AVERAGE REVIEWS",
                f"{review_data['number_of_reviews'].mean():.1f}",
                "Average reviews per listing"
            ),
            (
                "LISTINGS WITH REVIEWS",
                f"{(review_data['number_of_reviews'] > 0).sum():,}",
                "Listings having at least one review"
            )
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                review_data,
                x="number_of_reviews",
                nbins=45,
                title="Distribution of Reviews",
                color_discrete_sequence=[T["accent"]]
            )

            make_chart(fig)

        with col2:

            if "review_rate_number" in filtered.columns:

                rating_data = (
                    filtered["review_rate_number"]
                    .value_counts()
                    .sort_index()
                    .reset_index()
                )

                rating_data.columns = ["Rating", "Listings"]

                fig = px.bar(
                    rating_data,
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
                color="room_type",
                title="Average Reviews by Room Type"
            )

            make_chart(fig)


        if "reviews_per_month" in filtered.columns:

            fig = px.histogram(
                filtered.dropna(subset=["reviews_per_month"]),
                x="reviews_per_month",
                nbins=35,
                title="Reviews per Month",
                color_discrete_sequence=[T["accent2"]]
            )

            make_chart(fig)


# =====================================================
# 14. AVAILABILITY ANALYSIS
# =====================================================

elif page == "📅 Availability Analysis":

    heading(
        "📅 Availability & Booking",
        "Explore yearly availability and instant booking behaviour."
    )

    if "availability_365" not in filtered.columns:

        st.warning("Availability 365 column was not found.")

    else:

        availability_data = filtered.dropna(
            subset=["availability_365"]
        )

        show_metrics([
            (
                "AVERAGE AVAILABLE DAYS",
                f"{availability_data['availability_365'].mean():.0f}",
                "Average days available"
            ),
            (
                "AVAILABLE ALL YEAR",
                f"{(availability_data['availability_365'] >= 365).sum():,}",
                "Listings available for 365 days"
            ),
            (
                "ZERO AVAILABILITY",
                f"{(availability_data['availability_365'] == 0).sum():,}",
                "Listings with zero available days"
            )
        ])

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                availability_data,
                x="availability_365",
                nbins=40,
                title="Availability Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            make_chart(fig)

        with col2:

            if "room_type" in availability_data.columns:

                room_availability = (
                    availability_data.groupby("room_type")["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    room_availability,
                    x="room_type",
                    y="availability_365",
                    color="room_type",
                    title="Average Availability by Room Type"
                )

                make_chart(fig)


        if "instant_bookable" in filtered.columns:

            instant_data = (
                filtered["instant_bookable"]
                .value_counts(dropna=False)
                .reset_index()
            )

            instant_data.columns = [
                "Instant Booking",
                "Listings"
            ]

            fig = px.pie(
                instant_data,
                names="Instant Booking",
                values="Listings",
                hole=0.55,
                title="Instant Booking Distribution"
            )

            make_chart(fig)


# =====================================================
# 15. DATASET EXPLORER
# =====================================================

elif page == "🔎 Dataset Explorer":

    heading(
        "🔎 Dataset Explorer",
        "Search, view and download your filtered Airbnb records."
    )

    search_text = st.text_input(
        "🔍 Search Dataset",
        placeholder="Search neighbourhood, room type, host name..."
    )

    view_data = filtered.copy()

    if search_text:

        text_columns = view_data.select_dtypes(
            include=["object", "string"]
        ).columns

        search_mask = pd.Series(
            False,
            index=view_data.index
        )

        for col in text_columns:

            search_mask |= (
                view_data[col]
                .astype("string")
                .str.contains(
                    search_text,
                    case=False,
                    na=False
                )
            )

        view_data = view_data[search_mask]


    st.caption(
        f"Found {len(view_data):,} matching records"
    )

    st.dataframe(
        view_data.head(5000),
        use_container_width=True,
        height=500
    )

    st.download_button(
        "⬇️ Download Filtered Dataset",
        data=view_data.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_filtered_data.csv",
        mime="text/csv",
        use_container_width=True
    )

    with st.expander("📋 Dataset Columns and Data Types"):

        schema = pd.DataFrame({
            "Column Name": df.columns,
            "Data Type": df.dtypes.astype(str).values
        })

        st.dataframe(
            schema,
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# 16. DATA QUALITY
# =====================================================

elif page == "🧹 Data Quality":

    heading(
        "🧹 Data Quality Report",
        "Review missing values, duplicate records and numeric relationships."
    )

    missing_data = df.isnull().sum().reset_index()

    missing_data.columns = [
        "Column",
        "Missing Values"
    ]

    missing_data["Missing Percentage"] = (
        missing_data["Missing Values"] / len(df) * 100
    ).round(2)

    duplicate_count = int(df.duplicated().sum())

    show_metrics([
        (
            "TOTAL ROWS",
            f"{len(df):,}",
            "Total dataset records"
        ),
        (
            "TOTAL COLUMNS",
            f"{df.shape[1]:,}",
            "Total dataset columns"
        ),
        (
            "DUPLICATE ROWS",
            f"{duplicate_count:,}",
            "Exact duplicate records"
        ),
        (
            "MISSING CELLS",
            f"{df.isnull().sum().sum():,}",
            "Total missing values"
        )
    ])

    col1, col2 = st.columns(2)

    with col1:

        missing_top = (
            missing_data
            .sort_values("Missing Percentage", ascending=False)
            .head(20)
        )

        fig = px.bar(
            missing_top,
            x="Missing Percentage",
            y="Column",
            orientation="h",
            title="Missing Values by Column",
            color="Missing Percentage",
            color_continuous_scale="Reds"
        )

        make_chart(fig, 520)


    with col2:

        numeric_data = df.select_dtypes(
            include=np.number
        )

        if numeric_data.shape[1] >= 2:

            correlation = numeric_data.corr()

            fig = px.imshow(
                correlation,
                text_auto=".2f",
                aspect="auto",
                title="Correlation Heatmap",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1
            )

            make_chart(fig, 520)

        else:

            st.info(
                "Not enough numeric columns for correlation analysis."
            )


    st.markdown("#### 📋 Missing Values Summary")

    st.dataframe(
        missing_data.sort_values(
            "Missing Percentage",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Data Quality Report",
        data=missing_data.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_data_quality_report.csv",
        mime="text/csv"
    )


# =====================================================
# 17. FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    f"""
    <div style="text-align:center; padding:10px; color:{T['muted']};">
        🏡 <b>Airbnb Pro Analytics</b><br>
        Built with Streamlit, Pandas, NumPy and Plotly<br>
        Interactive Dashboard | Data Analysis | Visualization
    </div>
    """,
    unsafe_allow_html=True
)
