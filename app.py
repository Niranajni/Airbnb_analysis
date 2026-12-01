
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
    page_title="Airbnb Pro | Market Intelligence",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================================
# 1. THEMES
# ==========================================================

THEMES = {
    "Midnight Dark": {
        "bg": "#0B1220",
        "sidebar": "#101B2D",
        "panel": "#152238",
        "text": "#F1F5F9",
        "muted": "#A5B4C7",
        "accent": "#35C6B4",
        "accent2": "#6D91F5",
        "border": "#293B55",
        "plot": "plotly_dark"
    },
    "Ocean Blue": {
        "bg": "#0D1B2A",
        "sidebar": "#14283D",
        "panel": "#19344D",
        "text": "#F0F7FF",
        "muted": "#B1C5D8",
        "accent": "#39C6D2",
        "accent2": "#8C9EFF",
        "border": "#31516C",
        "plot": "plotly_dark"
    },
    "Pearl Light": {
        "bg": "#F3F6FB",
        "sidebar": "#FFFFFF",
        "panel": "#FFFFFF",
        "text": "#172B4D",
        "muted": "#64748B",
        "accent": "#087F8C",
        "accent2": "#5276D9",
        "border": "#E0E7F0",
        "plot": "plotly_white"
    },
    "Forest Green": {
        "bg": "#10251E",
        "sidebar": "#173329",
        "panel": "#1D3D30",
        "text": "#F0F7F1",
        "muted": "#B0C8B8",
        "accent": "#65D6A5",
        "accent2": "#D5B46A",
        "border": "#355B48",
        "plot": "plotly_dark"
    }
}

# ==========================================================
# 2. HELPER FUNCTIONS
# ==========================================================

def clean_text(series):
    return (
        series.astype("string")
        .str.strip()
        .replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    )


def numeric_clean(series):
    return pd.to_numeric(
        series.astype("string")
        .str.replace(r"[$,]", "", regex=True)
        .str.replace(r"\s+", "", regex=True),
        errors="coerce"
    )


def format_money(value):
    if pd.isna(value):
        return "N/A"
    return f"${value:,.2f}"


def available_columns(frame, columns):
    return [c for c in columns if c in frame.columns]


def section_heading(title, description=""):
    st.markdown(f"### {title}")
    if description:
        st.caption(description)


def show_metrics(items):
    columns = st.columns(len(items))
    for col, (label, value, help_text) in zip(columns, items):
        col.metric(label, value, help=help_text)


def chart_style(fig, theme, height=390):
    fig.update_layout(
        template=theme["plot"],
        height=height,
        margin=dict(l=18, r=18, t=55, b=25),
        font=dict(
            family="Arial",
            size=12,
            color=theme["text"]
        ),
        paper_bgcolor=theme["panel"],
        plot_bgcolor=theme["panel"],
        title_font=dict(size=16, color=theme["text"]),
        legend_title_text="",
        hoverlabel=dict(font_size=12)
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=theme["border"]
    )

    fig.update_yaxes(
        gridcolor=theme["border"],
        zeroline=False,
        linecolor=theme["border"]
    )

    return fig


def show_chart(fig, theme, height=390, key=None):
    fig = chart_style(fig, theme, height)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displaylogo": False,
            "scrollZoom": True,
            "responsive": True
        },
        key=key
    )


@st.cache_data(show_spinner=False)
def read_uploaded_csv(file_bytes):
    return pd.read_csv(
        BytesIO(file_bytes),
        low_memory=False
    )


@st.cache_data(show_spinner=False)
def read_local_csv(path, modified_time):
    return pd.read_csv(path, low_memory=False)


# ==========================================================
# 3. SIDEBAR - THEME AND DATA SOURCE
# ==========================================================

with st.sidebar:
    st.markdown("## 🏡 Airbnb Pro")
    st.caption("MARKET INTELLIGENCE PLATFORM")
    st.markdown("---")

    theme_name = st.selectbox(
        "🎨 Dashboard Theme",
        list(THEMES.keys()),
        index=0
    )

T = THEMES[theme_name]

# ==========================================================
# 4. CUSTOM CSS
# ==========================================================

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {T['bg']};
        color: {T['text']};
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    [data-testid="stSidebar"] {{
        background: {T['sidebar']};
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

    h1, h2, h3, h4, h5 {{
        color: {T['text']} !important;
        letter-spacing: -0.025em;
    }}

    p, label, .stCaption {{
        color: {T['muted']};
    }}

    .hero {{
        background: linear-gradient(
            115deg,
            {T['panel']},
            {T['bg']}
        );
        border: 1px solid {T['border']};
        border-radius: 20px;
        padding: 28px 30px;
        margin-bottom: 20px;
    }}

    .hero-kicker {{
        color: {T['accent']};
        font-size: 0.74rem;
        font-weight: 800;
        letter-spacing: 0.14em;
    }}

    .hero h1 {{
        color: {T['text']} !important;
        font-size: 2.15rem;
        margin: 9px 0 6px 0;
    }}

    .hero p {{
        color: {T['muted']};
        font-size: 1rem;
        margin-bottom: 0;
    }}

    .hero-tag {{
        display: inline-block;
        padding: 6px 11px;
        border-radius: 20px;
        margin: 14px 6px 0 0;
        font-size: 0.75rem;
        color: {T['accent']};
        background: {T['bg']};
        border: 1px solid {T['border']};
    }}

    div[data-testid="stMetric"] {{
        background: {T['panel']};
        border: 1px solid {T['border']};
        border-radius: 15px;
        padding: 17px 18px;
        box-shadow: 0 5px 20px rgba(0,0,0,0.10);
    }}

    div[data-testid="stMetric"] label {{
        color: {T['muted']} !important;
        font-size: 0.75rem;
        font-weight: 700;
    }}

    div[data-testid="stMetricValue"] {{
        color: {T['text']} !important;
        font-weight: 750;
    }}

    div[data-testid="stPlotlyChart"] {{
        background: {T['panel']};
        border: 1px solid {T['border']};
        border-radius: 15px;
        padding: 7px;
    }}

    div[data-testid="stTabs"] button {{
        color: {T['muted']} !important;
        font-weight: 700;
        font-size: 0.88rem;
    }}

    div[data-testid="stTabs"] button[aria-selected="true"] {{
        color: {T['accent']} !important;
        border-bottom-color: {T['accent']} !important;
    }}

    .stButton button,
    .stDownloadButton button {{
        border-radius: 10px;
        font-weight: 700;
    }}

    input, textarea {{
        color: {T['text']} !important;
    }}

    hr {{
        border-color: {T['border']};
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# 5. LOAD DATASET
# ==========================================================

with st.sidebar:
    st.markdown("---")
    st.markdown("### 📂 DATA SOURCE")

    uploaded_file = st.file_uploader(
        "Upload Airbnb CSV file",
        type=["csv"]
    )

    if st.button(
        "🔄 Refresh Dashboard",
        use_container_width=True
    ):
        st.cache_data.clear()
        st.rerun()

if uploaded_file is not None:
    try:
        raw_df = read_uploaded_csv(uploaded_file.getvalue())
        source_name = uploaded_file.name
    except Exception as error:
        st.error(f"Unable to read CSV file: {error}")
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
        (p for p in possible_files if p.exists()),
        None
    )

    if data_path is None:
        st.markdown(
            """
            <div class="hero">
                <div class="hero-kicker">
                    AIRBNB MARKET INTELLIGENCE
                </div>
                <h1>Welcome to Airbnb Pro 🏡</h1>
                <p>
                    Upload your Airbnb dataset using the left sidebar
                    to begin your analysis.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.info(
            "No default dataset found. Please upload your Airbnb CSV file."
        )
        st.stop()

    try:
        raw_df = read_local_csv(
            str(data_path),
            data_path.stat().st_mtime
        )
        source_name = data_path.name

    except Exception as error:
        st.error(f"Unable to load dataset: {error}")
        st.stop()


if raw_df.empty:
    st.error("The uploaded dataset is empty.")
    st.stop()

original_df = raw_df.copy()
df = raw_df.copy()

# ==========================================================
# 6. COLUMN STANDARDIZATION
# ==========================================================

df.columns = [
    str(c).strip().lower().replace(" ", "_").replace("-", "_")
    for c in df.columns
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
    "host_id": ["host_id"],
    "host_name": ["host_name"],
    "host_identity_verified": [
        "host_identity_verified",
        "host_verified"
    ],
    "number_of_reviews": [
        "number_of_reviews",
        "reviews_count"
    ],
    "reviews_per_month": ["reviews_per_month"],
    "availability_365": [
        "availability_365",
        "availability"
    ],
    "minimum_nights": [
        "minimum_nights",
        "min_nights"
    ],
    "latitude": ["latitude", "lat"],
    "longitude": ["longitude", "long", "lng"],
    "instant_bookable": ["instant_bookable"],
    "review_rate_number": [
        "review_rate_number",
        "review_rating",
        "rating"
    ],
    "calculated_host_listings_count": [
        "calculated_host_listings_count",
        "host_listings_count"
    ],
    "last_review": ["last_review"]
}

for target, possible_names in aliases.items():
    if target not in df.columns:
        source = next(
            (name for name in possible_names if name in df.columns),
            None
        )

        if source is not None:
            df[target] = df[source]


text_columns = [
    "neighbourhood_group",
    "neighbourhood",
    "room_type",
    "host_identity_verified",
    "instant_bookable",
    "host_name"
]

for column in text_columns:
    if column in df.columns:
        df[column] = clean_text(df[column])


if "neighbourhood_group" in df.columns:
    df["neighbourhood_group"] = (
        df["neighbourhood_group"].str.title()
    )

if "neighbourhood" in df.columns:
    df["neighbourhood"] = (
        df["neighbourhood"].str.title()
    )

if "room_type" in df.columns:
    df["room_type"] = (
        df["room_type"]
        .str.title()
        .replace({
            "Entire Home Or Apartment": "Entire home/apt",
            "Entire Home/Apt": "Entire home/apt",
            "Private Room": "Private room",
            "Shared Room": "Shared room",
            "Hotel Room": "Hotel room"
        })
    )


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

for column in numeric_columns:
    if column in df.columns:
        df[column] = numeric_clean(df[column])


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

if "number_of_reviews" in df.columns:
    df.loc[
        df["number_of_reviews"] < 0,
        "number_of_reviews"
    ] = np.nan

# ==========================================================
# 7. SIDEBAR FILTERS
# ==========================================================

with st.sidebar:
    st.markdown("---")
    st.markdown("### 🎛️ INTERACTIVE FILTERS")
    st.caption("Filters update all dashboard tabs.")

filtered = df.copy()

with st.sidebar:

    if "neighbourhood_group" in df.columns:
        area_options = sorted(
            df["neighbourhood_group"].dropna().unique().tolist()
        )

        selected_areas = st.multiselect(
            "📍 Neighbourhood Group",
            area_options,
            default=area_options
        )

        filtered = filtered[
            filtered["neighbourhood_group"].isin(selected_areas)
        ]

    if "neighbourhood" in df.columns:
        neighbourhood_options = sorted(
            filtered["neighbourhood"].dropna().unique().tolist()
        )

        selected_neighbourhoods = st.multiselect(
            "🏘️ Neighbourhood",
            neighbourhood_options,
            default=[]
        )

        if selected_neighbourhoods:
            filtered = filtered[
                filtered["neighbourhood"].isin(
                    selected_neighbourhoods
                )
            ]

    if "room_type" in df.columns:
        room_options = sorted(
            df["room_type"].dropna().unique().tolist()
        )

        selected_rooms = st.multiselect(
            "🛏️ Room Type",
            room_options,
            default=room_options
        )

        filtered = filtered[
            filtered["room_type"].isin(selected_rooms)
        ]

    if "price" in df.columns and df["price"].notna().any():
        price_values = df["price"].dropna()

        lower = int(max(0, price_values.quantile(0.01)))
        upper = int(price_values.quantile(0.99))
        upper = max(upper, lower + 1)

        price_range = st.slider(
            "💵 Nightly Price Range ($)",
            min_value=lower,
            max_value=upper,
            value=(lower, upper)
        )

        filtered = filtered[
            filtered["price"].between(
                price_range[0],
                price_range[1]
            ) | filtered["price"].isna()
        ]

    if "host_identity_verified" in df.columns:
        verification_options = sorted(
            df["host_identity_verified"].dropna().unique().tolist()
        )

        selected_verification = st.multiselect(
            "✅ Host Verification",
            verification_options,
            default=verification_options
        )

        filtered = filtered[
            filtered["host_identity_verified"].isin(
                selected_verification
            )
        ]

    if "instant_bookable" in df.columns:
        booking_options = sorted(
            df["instant_bookable"].dropna().unique().tolist()
        )

        selected_booking = st.multiselect(
            "⚡ Instant Booking",
            booking_options,
            default=booking_options
        )

        filtered = filtered[
            filtered["instant_bookable"].isin(
                selected_booking
            )
        ]

    st.markdown("---")

    st.caption(
        f"Filtered listings: {len(filtered):,} / {len(df):,}"
    )

    if st.button(
        "↩️ Reset All Filters",
        use_container_width=True
    ):
        st.rerun()


if filtered.empty:
    st.warning(
        "No listings match the selected filters. "
        "Please change the filters or reset them."
    )
    st.stop()

# ==========================================================
# 8. DASHBOARD HEADER
# ==========================================================

st.markdown(
    f"""
    <div class="hero">
        <div class="hero-kicker">
            AIRBNB MARKET INTELLIGENCE •
            {datetime.now().strftime('%d %b %Y')}
        </div>

        <h1>Airbnb Analytics Dashboard 🏡</h1>

        <p>
            Explore listing distribution, pricing patterns,
            host performance, guest reviews and property availability
            through interactive analytics.
        </p>

        <span class="hero-tag">📁 {source_name}</span>
        <span class="hero-tag">📊 {len(filtered):,} Listings</span>
        <span class="hero-tag">🎨 {theme_name}</span>
        <span class="hero-tag">⚡ Interactive Dashboard</span>
    </div>
    """,
    unsafe_allow_html=True
)

# ==========================================================
# 9. COMMON METRICS
# ==========================================================

avg_price = (
    filtered["price"].mean()
    if "price" in filtered.columns else np.nan
)

median_price = (
    filtered["price"].median()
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

# ==========================================================
# 10. HORIZONTAL NAVIGATION
# ==========================================================

(
    tab_map,
    tab_market,
    tab_price,
    tab_host,
    tab_reviews,
    tab_availability,
    tab_data,
    tab_quality
) = st.tabs([
    "🗺️ Location & Map",
    "📊 Market Overview",
    "💰 Pricing Analysis",
    "🧑‍💼 Host Analytics",
    "⭐ Reviews & Ratings",
    "📅 Availability",
    "🔎 Data Explorer",
    "🧹 Data Quality"
])

# ==========================================================
# TAB 1: LOCATION & MAP
# ==========================================================

with tab_map:

    section_heading(
        "📍 Location Intelligence",
        "Explore listing locations, neighbourhood concentration and room types."
    )

    show_metrics([
        ("TOTAL LISTINGS", f"{len(filtered):,}",
         "Listings after applying filters"),
        ("AVERAGE PRICE", format_money(avg_price),
         "Average nightly price"),
        ("UNIQUE HOSTS",
         f"{unique_hosts:,.0f}" if pd.notna(unique_hosts) else "N/A",
         "Distinct host IDs"),
        ("TOTAL REVIEWS",
         f"{total_reviews:,.0f}" if pd.notna(total_reviews) else "N/A",
         "Total reviews in filtered data")
    ])

    st.markdown("---")

    if (
        "latitude" in filtered.columns
        and "longitude" in filtered.columns
    ):

        map_data = filtered.dropna(
            subset=["latitude", "longitude"]
        ).copy()

        map_data = map_data[
            map_data["latitude"].between(-90, 90)
            & map_data["longitude"].between(-180, 180)
        ]

        if not map_data.empty:

            max_points = 12000

            if len(map_data) > max_points:
                map_data = map_data.sample(
                    n=max_points,
                    random_state=42
                )

            map_columns = available_columns(
                map_data,
                [
                    "room_type",
                    "neighbourhood_group",
                    "neighbourhood",
                    "price",
                    "number_of_reviews",
                    "review_rate_number",
                    "host_name"
                ]
            )

            map_col1, map_col2 = st.columns([3, 1])

            with map_col1:
                section_heading(
                    "Airbnb Listing Map",
                    "Hover over points to inspect listing details. "
                    "Use zoom and drag to explore."
                )

            with map_col2:
                colour_options = [
                    c for c in [
                        "room_type",
                        "neighbourhood_group",
                        "neighbourhood"
                    ]
                    if c in map_data.columns
                ]

                if colour_options:
                    map_colour = st.selectbox(
                        "Colour points by",
                        colour_options
                    )
                else:
                    map_colour = None

            fig = px.scatter_map(
                map_data,
                lat="latitude",
                lon="longitude",
                color=map_colour,
                hover_data=map_columns,
                zoom=9,
                height=610,
                map_style="open-street-map",
                color_discrete_sequence=px.colors.qualitative.Safe,
                title="Geographical Distribution of Airbnb Listings"
            )

            fig.update_traces(
                marker=dict(size=7, opacity=0.72)
            )

            fig.update_layout(
                margin=dict(l=0, r=0, t=45, b=0),
                paper_bgcolor=T["panel"],
                font_color=T["text"]
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={
                    "displaylogo": False,
                    "scrollZoom": True
                },
                key="airbnb_location_map"
            )

            st.caption(
                f"Map contains {len(map_data):,} plotted listings. "
                "Large datasets are sampled for smooth performance."
            )

        else:
            st.info("No valid latitude and longitude records available.")

    else:
        st.info(
            "The interactive map requires latitude and longitude columns."
        )

    st.markdown("---")

    section_heading(
        "Neighbourhood Performance",
        "Compare listing concentration and average prices across areas."
    )

    c1, c2 = st.columns(2)

    if "neighbourhood_group" in filtered.columns:

        with c1:
            area_counts = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            area_counts.columns = ["Area", "Listings"]

            fig = px.bar(
                area_counts.sort_values("Listings"),
                x="Listings",
                y="Area",
                orientation="h",
                color="Listings",
                color_continuous_scale="Teal",
                title="Listings by Neighbourhood Group"
            )

            show_chart(fig, T)

        with c2:
            if "price" in filtered.columns:
                area_price = (
                    filtered.groupby("neighbourhood_group")["price"]
                    .mean()
                    .reset_index()
                    .sort_values("price")
                )

                fig = px.bar(
                    area_price,
                    x="price",
                    y="neighbourhood_group",
                    orientation="h",
                    color="price",
                    color_continuous_scale="Blues",
                    title="Average Price by Neighbourhood Group",
                    labels={
                        "price": "Average Price ($)",
                        "neighbourhood_group": "Area"
                    }
                )

                show_chart(fig, T)

    if "neighbourhood" in filtered.columns:

        top_neighbourhoods = (
            filtered["neighbourhood"]
            .value_counts()
            .head(15)
            .sort_values()
            .reset_index()
        )

        top_neighbourhoods.columns = [
            "Neighbourhood",
            "Listings"
        ]

        fig = px.bar(
            top_neighbourhoods,
            x="Listings",
            y="Neighbourhood",
            orientation="h",
            color="Listings",
            color_continuous_scale="Viridis",
            title="Top 15 Neighbourhoods by Listings"
        )

        show_chart(fig, T, height=500)


# ==========================================================
# TAB 2: MARKET OVERVIEW
# ==========================================================

with tab_market:

    section_heading(
        "📊 Market Overview",
        "A high-level snapshot of the Airbnb market and listing distribution."
    )

    show_metrics([
        ("TOTAL LISTINGS", f"{len(filtered):,}",
         "Filtered property listings"),
        ("AVERAGE PRICE", format_money(avg_price),
         "Mean nightly price"),
        ("MEDIAN PRICE", format_money(median_price),
         "Median nightly price"),
        ("UNIQUE HOSTS",
         f"{unique_hosts:,.0f}" if pd.notna(unique_hosts) else "N/A",
         "Distinct hosts"),
        ("TOTAL REVIEWS",
         f"{total_reviews:,.0f}" if pd.notna(total_reviews) else "N/A",
         "Sum of reviews")
    ])

    st.markdown("---")

    c1, c2 = st.columns(2)

    if "room_type" in filtered.columns:

        with c1:
            room_counts = (
                filtered["room_type"]
                .value_counts()
                .reset_index()
            )

            room_counts.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_counts,
                names="Room Type",
                values="Listings",
                hole=0.58,
                title="Listing Distribution by Room Type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )

            show_chart(fig, T)

    if "neighbourhood_group" in filtered.columns:

        with c2:
            area_counts = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            area_counts.columns = ["Area", "Listings"]

            fig = px.bar(
                area_counts.sort_values("Listings"),
                x="Listings",
                y="Area",
                orientation="h",
                color="Listings",
                color_continuous_scale="Teal",
                title="Listings Across Areas"
            )

            show_chart(fig, T)

    c3, c4 = st.columns(2)

    if "price" in filtered.columns:

        with c3:
            price_data = filtered.dropna(subset=["price"])

            fig = px.histogram(
                price_data,
                x="price",
                nbins=50,
                marginal="box",
                title="Nightly Price Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            fig.update_xaxes(title="Nightly Price ($)")
            show_chart(fig, T)

    if "number_of_reviews" in filtered.columns:

        with c4:
            review_data = filtered.dropna(
                subset=["number_of_reviews"]
            )

            fig = px.histogram(
                review_data,
                x="number_of_reviews",
                nbins=45,
                title="Review Count Distribution",
                color_discrete_sequence=[T["accent2"]]
            )

            show_chart(fig, T)

    if (
        "room_type" in filtered.columns
        and "price" in filtered.columns
    ):

        section_heading(
            "Room Type and Price Comparison",
            "Compare the average nightly price for different room types."
        )

        room_price = (
            filtered.groupby("room_type")["price"]
            .mean()
            .reset_index()
            .sort_values("price", ascending=False)
        )

        fig = px.bar(
            room_price,
            x="room_type",
            y="price",
            color="room_type",
            title="Average Price by Room Type",
            labels={
                "room_type": "Room Type",
                "price": "Average Price ($)"
            }
        )

        show_chart(fig, T)


# ==========================================================
# TAB 3: PRICING ANALYSIS
# ==========================================================

with tab_price:

    section_heading(
        "💰 Pricing Intelligence",
        "Understand nightly price distribution and price differences."
    )

    if "price" not in filtered.columns:

        st.warning("The dataset does not contain a price column.")

    else:

        prices = filtered.dropna(subset=["price"])

        if prices.empty:
            st.warning("No valid price records are available.")

        else:

            show_metrics([
                ("AVERAGE PRICE", format_money(prices["price"].mean()),
                 "Mean nightly price"),
                ("MEDIAN PRICE", format_money(prices["price"].median()),
                 "Median nightly price"),
                ("MINIMUM PRICE", format_money(prices["price"].min()),
                 "Lowest valid price"),
                ("MAXIMUM PRICE", format_money(prices["price"].max()),
                 "Highest valid price"),
                ("VALID PRICE RECORDS", f"{len(prices):,}",
                 "Listings with valid prices")
            ])

            st.markdown("---")

            c1, c2 = st.columns(2)

            with c1:
                fig = px.histogram(
                    prices,
                    x="price",
                    nbins=55,
                    marginal="box",
                    title="Nightly Price Distribution",
                    color_discrete_sequence=[T["accent"]]
                )

                show_chart(fig, T)

            with c2:
                if "room_type" in prices.columns:
                    fig = px.box(
                        prices,
                        x="room_type",
                        y="price",
                        color="room_type",
                        points="outliers",
                        title="Price Spread by Room Type"
                    )

                    show_chart(fig, T)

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
                    x="Average Price",
                    y="Neighbourhood Group",
                    orientation="h",
                    color="Average Price",
                    color_continuous_scale="Blues",
                    title="Average Nightly Price by Area"
                )

                show_chart(fig, T)

                st.markdown("#### Area-wise Price Summary")

                st.dataframe(
                    area_price.sort_values(
                        "Average Price",
                        ascending=False
                    ),
                    use_container_width=True,
                    hide_index=True
                )

            if "minimum_nights" in prices.columns:

                c1, c2 = st.columns(2)

                with c1:
                    fig = px.scatter(
                        prices,
                        x="minimum_nights",
                        y="price",
                        color=(
                            "room_type"
                            if "room_type" in prices.columns
                            else None
                        ),
                        title="Minimum Nights vs Price",
                        opacity=0.55
                    )

                    show_chart(fig, T)

                with c2:
                    if "availability_365" in prices.columns:
                        fig = px.scatter(
                            prices,
                            x="availability_365",
                            y="price",
                            color=(
                                "room_type"
                                if "room_type" in prices.columns
                                else None
                            ),
                            title="Availability vs Nightly Price",
                            opacity=0.55
                        )

                        show_chart(fig, T)


# ==========================================================
# TAB 4: HOST ANALYTICS
# ==========================================================

with tab_host:

    section_heading(
        "🧑‍💼 Host Performance",
        "Understand host portfolios, verification and listing performance."
    )

    if "host_id" not in filtered.columns:

        st.warning("Host analysis requires a host_id column.")

    else:

        aggregation = {
            "Listings": ("host_id", "size")
        }

        if "price" in filtered.columns:
            aggregation["Average Price"] = ("price", "mean")

        if "number_of_reviews" in filtered.columns:
            aggregation["Total Reviews"] = (
                "number_of_reviews",
                "sum"
            )

        host_summary = (
            filtered.groupby("host_id", dropna=False)
            .agg(**aggregation)
            .reset_index()
        )

        multi_listing_hosts = int(
            (host_summary["Listings"] > 1).sum()
        )

        top_host_count = (
            int(host_summary["Listings"].max())
            if not host_summary.empty else 0
        )

        show_metrics([
            ("UNIQUE HOSTS",
             f"{filtered['host_id'].nunique():,}",
             "Distinct host IDs"),
            ("MULTI-LISTING HOSTS",
             f"{multi_listing_hosts:,}",
             "Hosts with more than one listing"),
            ("TOP HOST LISTINGS",
             f"{top_host_count:,}",
             "Maximum listings by one host")
        ])

        st.markdown("---")

        top_hosts = (
            host_summary
            .sort_values("Listings", ascending=False)
            .head(15)
            .copy()
        )

        top_hosts["Host ID"] = top_hosts["host_id"].astype(str)

        fig = px.bar(
            top_hosts.sort_values("Listings"),
            x="Listings",
            y="Host ID",
            orientation="h",
            color="Listings",
            color_continuous_scale="Teal",
            title="Top 15 Hosts by Number of Listings"
        )

        show_chart(fig, T, height=520)

        c1, c2 = st.columns(2)

        if "host_identity_verified" in filtered.columns:

            with c1:
                verification = (
                    filtered["host_identity_verified"]
                    .fillna("Unknown")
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
                    title="Host Verification Distribution"
                )

                show_chart(fig, T)

            with c2:
                if "price" in filtered.columns:
                    verification_price = (
                        filtered
                        .groupby("host_identity_verified")["price"]
                        .mean()
                        .reset_index()
                    )

                    fig = px.bar(
                        verification_price,
                        x="host_identity_verified",
                        y="price",
                        color="host_identity_verified",
                        title="Average Price by Verification Status",
                        labels={
                            "host_identity_verified": "Verification",
                            "price": "Average Price ($)"
                        }
                    )

                    show_chart(fig, T)

        if "host_name" in filtered.columns:

            host_names = (
                filtered.groupby("host_name", dropna=False)
                .size()
                .reset_index(name="Listings")
                .sort_values("Listings", ascending=False)
                .head(20)
            )

            st.markdown("#### Most Active Host Names")

            st.dataframe(
                host_names,
                use_container_width=True,
                hide_index=True
            )

        st.markdown("#### Top Host Listing Summary")

        st.dataframe(
            host_summary.sort_values(
                "Listings",
                ascending=False
            ).head(50),
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# TAB 5: REVIEWS & RATINGS
# ==========================================================

with tab_reviews:

    section_heading(
        "⭐ Guest & Review Insights",
        "Explore review activity, guest engagement and listing ratings."
    )

    if "number_of_reviews" not in filtered.columns:

        st.warning("Review analysis requires a number_of_reviews column.")

    else:

        review_data = filtered.dropna(
            subset=["number_of_reviews"]
        )

        total_review_count = review_data["number_of_reviews"].sum()
        average_reviews = review_data["number_of_reviews"].mean()

        listings_with_reviews = int(
            (review_data["number_of_reviews"] > 0).sum()
        )

        show_metrics([
            ("TOTAL REVIEWS", f"{total_review_count:,.0f}",
             "Total review count"),
            ("AVG. REVIEWS",
             f"{average_reviews:.1f}" if pd.notna(average_reviews) else "N/A",
             "Average reviews per listing"),
            ("LISTINGS WITH REVIEWS",
             f"{listings_with_reviews:,}",
             "Listings with at least one review")
        ])

        st.markdown("---")

        c1, c2 = st.columns(2)

        with c1:
            fig = px.histogram(
                review_data,
                x="number_of_reviews",
                nbins=45,
                title="Distribution of Review Counts",
                color_discrete_sequence=[T["accent2"]]
            )

            show_chart(fig, T)

        with c2:
            if "review_rate_number" in filtered.columns:

                ratings = (
                    filtered["review_rate_number"]
                    .dropna()
                    .value_counts()
                    .sort_index()
                    .reset_index()
                )

                ratings.columns = ["Rating", "Listings"]

                fig = px.bar(
                    ratings,
                    x="Rating",
                    y="Listings",
                    title="Listing Rating Distribution",
                    color="Listings",
                    color_continuous_scale="Sunset"
                )

                show_chart(fig, T)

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
                title="Average Reviews by Room Type",
                labels={
                    "room_type": "Room Type",
                    "number_of_reviews": "Average Reviews"
                }
            )

            show_chart(fig, T)

        if "reviews_per_month" in filtered.columns:

            monthly_reviews = filtered.dropna(
                subset=["reviews_per_month"]
            )

            fig = px.histogram(
                monthly_reviews,
                x="reviews_per_month",
                nbins=35,
                title="Reviews per Month Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            show_chart(fig, T)

        if "last_review" in filtered.columns:

            review_dates = filtered.dropna(
                subset=["last_review"]
            ).copy()

            review_dates["last_review"] = pd.to_datetime(
                review_dates["last_review"],
                errors="coerce"
            )

            review_dates = review_dates.dropna(
                subset=["last_review"]
            )

            if not review_dates.empty:

                review_trend = (
                    review_dates
                    .set_index("last_review")
                    .resample("ME")
                    .size()
                    .reset_index(name="Review Records")
                )

                fig = px.line(
                    review_trend,
                    x="last_review",
                    y="Review Records",
                    markers=True,
                    title="Review Activity Over Time",
                    color_discrete_sequence=[T["accent"]]
                )

                fig.update_layout(
                    xaxis_title="Month",
                    yaxis_title="Number of Review Records"
                )

                show_chart(fig, T)


# ==========================================================
# TAB 6: AVAILABILITY & BOOKING
# ==========================================================

with tab_availability:

    section_heading(
        "📅 Availability & Booking",
        "Study property availability and instant-booking patterns."
    )

    if "availability_365" not in filtered.columns:

        st.warning("Availability analysis requires availability_365.")

    else:

        availability = filtered.dropna(
            subset=["availability_365"]
        )

        average_days = availability["availability_365"].mean()

        full_year = int(
            (availability["availability_365"] >= 365).sum()
        )

        unavailable = int(
            (availability["availability_365"] == 0).sum()
        )

        show_metrics([
            ("AVG. AVAILABLE DAYS",
             f"{average_days:.0f}" if pd.notna(average_days) else "N/A",
             "Mean available days in a year"),
            ("AVAILABLE ALL YEAR",
             f"{full_year:,}",
             "Listings available for 365 days"),
            ("ZERO AVAILABILITY",
             f"{unavailable:,}",
             "Listings with zero available days")
        ])

        st.markdown("---")

        c1, c2 = st.columns(2)

        with c1:
            fig = px.histogram(
                availability,
                x="availability_365",
                nbins=40,
                title="Availability Days Distribution",
                color_discrete_sequence=[T["accent"]]
            )

            show_chart(fig, T)

        with c2:
            if "room_type" in availability.columns:

                room_availability = (
                    availability.groupby("room_type")["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    room_availability,
                    x="room_type",
                    y="availability_365",
                    color="room_type",
                    title="Average Availability by Room Type",
                    labels={
                        "room_type": "Room Type",
                        "availability_365": "Average Available Days"
                    }
                )

                show_chart(fig, T)

        if "instant_bookable" in filtered.columns:

            instant = (
                filtered["instant_bookable"]
                .fillna("Unknown")
                .value_counts()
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
                title="Instant Booking Distribution"
            )

            show_chart(fig, T)


# ==========================================================
# TAB 7: DATA EXPLORER
# ==========================================================

with tab_data:

    section_heading(
        "🔎 Dataset Explorer",
        "Search, inspect, filter and download listing records."
    )

    search_text = st.text_input(
        "🔍 Search dataset",
        placeholder="Search neighbourhood, host, room type or other text..."
    )

    view_df = filtered.copy()

    if search_text.strip():

        text_cols = view_df.select_dtypes(
            include=["object", "string"]
        ).columns.tolist()

        if text_cols:

            search_mask = pd.Series(
                False,
                index=view_df.index
            )

            for column in text_cols:

                search_mask |= (
                    view_df[column]
                    .astype("string")
                    .str.contains(
                        search_text,
                        case=False,
                        na=False,
                        regex=False
                    )
                )

            view_df = view_df[search_mask]

    st.caption(
        f"Search results: {len(view_df):,} records"
    )

    st.dataframe(
        view_df.head(5000),
        use_container_width=True,
        height=520,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Filtered Dataset (CSV)",
        data=view_df.to_csv(index=False).encode("utf-8"),
        file_name="airbnb_filtered_data.csv",
        mime="text/csv",
        use_container_width=True
    )

    with st.expander("📋 Dataset Columns and Data Types"):

        schema = pd.DataFrame({
            "Column": df.columns,
            "Data Type": [
                str(dtype) for dtype in df.dtypes
            ],
            "Missing Values": [
                int(df[c].isna().sum()) for c in df.columns
            ]
        })

        st.dataframe(
            schema,
            use_container_width=True,
            hide_index=True
        )

    with st.expander("👀 View Raw Dataset Preview"):

        st.dataframe(
            original_df.head(20),
            use_container_width=True,
            hide_index=True
        )


# ==========================================================
# TAB 8: DATA QUALITY
# ==========================================================

with tab_quality:

    section_heading(
        "🧹 Data Quality Report",
        "Review missing values, duplicate rows and numerical relationships."
    )

    missing = df.isna().sum().reset_index()

    missing.columns = [
        "Column",
        "Missing Values"
    ]

    missing["Missing Percentage"] = (
        missing["Missing Values"] / max(len(df), 1) * 100
    ).round(2)

    duplicate_count = int(df.duplicated().sum())
    missing_cells = int(df.isna().sum().sum())

    show_metrics([
        ("TOTAL ROWS", f"{len(df):,}",
         "Loaded dataset rows"),
        ("TOTAL COLUMNS", f"{df.shape[1]:,}",
         "Dataset columns"),
        ("DUPLICATE ROWS", f"{duplicate_count:,}",
         "Exact duplicate records"),
        ("MISSING CELLS", f"{missing_cells:,}",
         "Total missing values")
    ])

    st.markdown("---")

    c1, c2 = st.columns(2)

    with c1:

        missing_plot = (
            missing.sort_values(
                "Missing Percentage",
                ascending=True
            ).tail(20)
        )

        fig = px.bar(
            missing_plot,
            x="Missing Percentage",
            y="Column",
            orientation="h",
            color="Missing Percentage",
            color_continuous_scale="Reds",
            title="Top 20 Columns by Missing Values"
        )

        show_chart(fig, T, height=520)

    with c2:

        numeric_df = df.select_dtypes(
            include=np.number
        )

        if numeric_df.shape[1] >= 2:

            correlation = numeric_df.corr(
                numeric_only=True
            )

            fig = px.imshow(
                correlation,
                text_auto=".2f",
                aspect="auto",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1,
                title="Numerical Feature Correlation"
            )

            show_chart(fig, T, height=520)

        else:
            st.info(
                "At least two numerical columns are required "
                "to display a correlation heatmap."
            )

    st.markdown("#### Missing Value Summary")

    st.dataframe(
        missing.sort_values(
            "Missing Percentage",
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

    st.markdown("#### Numerical Dataset Summary")

    numeric_summary = (
        df.select_dtypes(include=np.number)
        .describe()
        .T
        .reset_index()
        .rename(columns={"index": "Column"})
    )

    st.dataframe(
        numeric_summary,
        use_container_width=True
    )


# ==========================================================
# FOOTER
# ==========================================================

st.markdown("---")

st.markdown(
    f"""
    <div style="text-align:center; padding:12px 0;">

        <div style="color:{T['accent']}; font-weight:800;">
            🏡 AIRBNB PRO ANALYTICS
        </div>

        <div style="color:{T['muted']}; font-size:0.82rem;">
            Interactive Market Intelligence Dashboard
            · Built with Streamlit, Pandas, NumPy and Plotly
        </div>

        <div style="color:{T['muted']}; font-size:0.75rem; margin-top:5px;">
            Data source: {source_name}
        </div>

    </div>
    """,
    unsafe_allow_html=True
)
