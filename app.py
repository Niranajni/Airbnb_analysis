
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Airbnb Explorer | Analytics",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. PROFESSIONAL DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
    linear-gradient(rgba(7,17,32,0.94),rgba(7,17,32,0.94)),
    url("https://images.unsplash.com/photo-1519608487953-e999c86e7455?auto=format&fit=crop&w=2000&q=85");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
    color: white;
}

[data-testid="stSidebar"] {
    background: #0B192B;
    border-right: 1px solid #243B52;
}

.block-container {
    max-width: 1500px;
    padding-top: 2rem;
}

.hero {
    background: linear-gradient(110deg,#12314C,#087F8C);
    padding: 32px;
    border-radius: 20px;
    margin-bottom: 25px;
    border: 1px solid rgba(255,255,255,.13);
}

.hero h1 {
    font-size: 36px;
    font-weight: 800;
    color: white;
}

.hero p {
    color: #D3E8EF;
    font-size: 15px;
}

.metric {
    background: linear-gradient(145deg,#18334B,#10253B);
    border: 1px solid #31546A;
    padding: 20px;
    border-radius: 16px;
    min-height: 115px;
}

.metric-label {
    color: #B7CBD8;
    font-size: 12px;
    text-transform: uppercase;
    font-weight: 700;
}

.metric-value {
    color: #FFFFFF;
    font-size: 27px;
    font-weight: 800;
    margin-top: 10px;
}

.section {
    color: #FFFFFF;
    font-size: 23px;
    font-weight: 800;
    margin-top: 25px;
    margin-bottom: 5px;
}

.sub {
    color: #AFC5D7;
    font-size: 13px;
    margin-bottom: 18px;
}

div[data-testid="stTabs"] button {
    color: white;
    font-weight: 700;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #38D9C5;
    border-bottom-color: #38D9C5;
}

.stButton > button {
    background: #0E9B9B;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
}

.stDownloadButton > button {
    background: #0E9B9B;
    color: white;
    border: none;
    border-radius: 10px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. LOAD DATASET
# =====================================================

@st.cache_data
def load_data(path, modified):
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

    df = df.dropna(how="all").dropna(axis=1, how="all")

    rename = {
        "name": "listing_name",
        "neighbourhood_group": "neighbourhood_group",
        "neighbourhood": "neighbourhood",
        "room_type": "room_type"
    }

    df = df.rename(columns=rename)

    numeric_columns = [
        "id", "host_id", "lat", "long",
        "price", "service_fee", "minimum_nights",
        "number_of_reviews", "reviews_per_month",
        "review_rate_number", "availability_365",
        "calculated_host_listings_count"
    ]

    for col in numeric_columns:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype(str)
                .str.replace(r"[$, ]", "", regex=True),
                errors="coerce"
            )

    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype("string").str.strip()

    df = df.drop_duplicates()

    return df


# =====================================================
# 4. SIDEBAR DATA UPLOAD
# =====================================================

st.sidebar.markdown("## 🏙️ AIRBNB EXPLORER")
st.sidebar.caption("Interactive Property Intelligence")

uploaded_file = st.sidebar.file_uploader(
    "Upload Airbnb CSV",
    type=["csv"]
)

if st.sidebar.button("🔄 Refresh Dashboard", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

try:

    if uploaded_file is not None:

        raw_df = pd.read_csv(uploaded_file, low_memory=False)

    else:

        paths = [
            Path("../Datasets/Airbnb_Open_Data.csv"),
            Path("Datasets/Airbnb_Open_Data.csv"),
            Path("Airbnb_Open_Data.csv")
        ]

        file_path = next((p for p in paths if p.exists()), None)

        if file_path is None:
            st.warning(
                "Upload Airbnb_Open_Data.csv or place it inside Datasets."
            )
            st.stop()

        raw_df = load_data(
            str(file_path.resolve()),
            file_path.stat().st_mtime
        )

    df = clean_data(raw_df)

except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

if df.empty:
    st.error("No data available.")
    st.stop()

if not {"lat", "long"}.issubset(df.columns):
    st.error("Latitude and longitude columns are required for the map.")
    st.stop()

if "price" not in df.columns:
    st.error("The dataset must contain a price column.")
    st.stop()


# =====================================================
# 5. SIDEBAR FILTERS
# =====================================================

st.sidebar.markdown("---")
st.sidebar.markdown("### 🎯 Explore Properties")

filtered = df.copy()

if "neighbourhood_group" in df.columns:

    locations = sorted(
        df["neighbourhood_group"].dropna().astype(str).unique()
    )

    selected_locations = st.sidebar.multiselect(
        "Select Location",
        locations,
        default=locations
    )

    if selected_locations:
        filtered = filtered[
            filtered["neighbourhood_group"].astype(str).isin(
                selected_locations
            )
        ]

if "neighbourhood" in filtered.columns:

    areas = sorted(
        filtered["neighbourhood"].dropna().astype(str).unique()
    )

    selected_areas = st.sidebar.multiselect(
        "Select Neighbourhood",
        areas
    )

    if selected_areas:
        filtered = filtered[
            filtered["neighbourhood"].astype(str).isin(selected_areas)
        ]

if "room_type" in filtered.columns:

    rooms = sorted(
        filtered["room_type"].dropna().astype(str).unique()
    )

    selected_rooms = st.sidebar.multiselect(
        "Room Type",
        rooms,
        default=rooms
    )

    if selected_rooms:
        filtered = filtered[
            filtered["room_type"].astype(str).isin(selected_rooms)
        ]

valid_prices = filtered["price"].dropna()

if not valid_prices.empty:

    low = max(0, int(valid_prices.min()))
    high = int(valid_prices.max())

    if low < high:

        price_range = st.sidebar.slider(
            "Price Range ($)",
            min_value=low,
            max_value=high,
            value=(low, high)
        )

        filtered = filtered[
            filtered["price"].between(
                price_range[0],
                price_range[1]
            )
        ]

if "host_identity_verified" in filtered.columns:

    verify = sorted(
        filtered["host_identity_verified"]
        .dropna().astype(str).unique()
    )

    selected_verify = st.sidebar.multiselect(
        "Host Verification",
        verify,
        default=verify
    )

    if selected_verify:
        filtered = filtered[
            filtered["host_identity_verified"]
            .astype(str).isin(selected_verify)
        ]

if filtered.empty:
    st.warning("No properties match your filters.")
    st.stop()


# =====================================================
# 6. CHART SETTINGS
# =====================================================

COLORS = [
    "#22D3C5",
    "#3B82F6",
    "#A78BFA",
    "#F59E0B",
    "#F472B6",
    "#34D399",
    "#60A5FA"
]


def chart_style(fig, height=400):

    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E6F0F7", family="DM Sans"),
        margin=dict(l=20, r=20, t=60, b=30),
        title_font=dict(size=17, color="white"),
        xaxis=dict(gridcolor="rgba(255,255,255,.08)"),
        yaxis=dict(gridcolor="rgba(255,255,255,.08)")
    )

    return fig


def show_chart(fig, key):
    st.plotly_chart(
        chart_style(fig),
        use_container_width=True,
        key=key
    )


def metric(label, value, note="Filtered dataset"):

    st.markdown(f"""
    <div class="metric">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div style="color:#38D9C5;font-size:11px;margin-top:5px;">
            {note}
        </div>
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# 7. MAIN HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <h1>🗺️ Airbnb Location Explorer</h1>
    <p>
    Discover properties across neighbourhoods.
    Explore pricing, property types, host performance
    and customer insights through interactive analytics.
    </p>
</div>
""", unsafe_allow_html=True)

st.caption(
    f"Total dataset records: {len(df):,} | "
    f"Currently selected: {len(filtered):,}"
)


# =====================================================
# 8. KPI SECTION
# =====================================================

st.markdown(
    '<div class="section">Executive Summary</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub">Key property and market indicators</div>',
    unsafe_allow_html=True
)

c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    metric("Total Listings", f"{len(filtered):,}")

with c2:
    metric("Average Price", f"${filtered['price'].mean():,.0f}")

with c3:
    metric(
        "Unique Hosts",
        f"{filtered['host_id'].nunique():,}"
        if "host_id" in filtered.columns else "N/A"
    )

with c4:
    metric(
        "Average Reviews",
        f"{filtered['number_of_reviews'].mean():.1f}"
        if "number_of_reviews" in filtered.columns else "N/A"
    )

with c5:
    metric(
        "Average Availability",
        f"{filtered['availability_365'].mean():.0f} days"
        if "availability_365" in filtered.columns else "N/A"
    )


# =====================================================
# 9. DASHBOARD TABS
# =====================================================

tabs = st.tabs([
    "🗺️ Property Map",
    "📊 Market Overview",
    "💰 Pricing Analytics",
    "👤 Host Insights",
    "⭐ Customer Reviews",
    "📅 Availability",
    "📁 Data Explorer"
])


# =====================================================
# TAB 1 - INTERACTIVE PROPERTY MAP
# =====================================================

with tabs[0]:

    st.markdown("### Explore Airbnb Properties")
    st.caption(
        "Explore the geographic distribution of listings "
        "and inspect property information."
    )

    map_df = filtered.dropna(subset=["lat", "long"]).copy()

    map_df = map_df[
        map_df["lat"].between(-90, 90)
        & map_df["long"].between(-180, 180)
    ]

    map_limit = st.selectbox(
        "Map display limit",
        [1000, 3000, 5000, 10000, 20000],
        index=2
    )

    if len(map_df) > map_limit:
        map_df = map_df.sample(
            map_limit,
            random_state=42
        )

    if not map_df.empty:

        colour = (
            "room_type"
            if "room_type" in map_df.columns else None
        )

        hover_columns = [
            c for c in [
                "listing_name",
                "neighbourhood",
                "neighbourhood_group",
                "price",
                "room_type",
                "number_of_reviews"
            ]
            if c in map_df.columns
        ]

        fig = px.scatter_map(
            map_df,
            lat="lat",
            lon="long",
            color=colour,
            hover_name=(
                "listing_name"
                if "listing_name" in map_df.columns else None
            ),
            hover_data=hover_columns,
            zoom=9,
            height=650,
            color_discrete_sequence=COLORS,
            title="Airbnb Property Geographic Distribution"
        )

        fig.update_layout(
            map_style="open-street-map",
            map_center=dict(
                lat=map_df["lat"].median(),
                lon=map_df["long"].median()
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="white",
            margin=dict(l=0, r=0, t=55, b=0)
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="main_airbnb_map"
        )

        st.caption(
            f"Showing {len(map_df):,} mapped listings. "
            "Hover over markers to explore property details."
        )

    else:
        st.warning("No valid geographic coordinates found.")

    st.markdown("### Property Location Summary")

    if "neighbourhood_group" in filtered.columns:

        loc_summary = (
            filtered.groupby("neighbourhood_group")
            .agg(
                Total_Listings=("price", "size"),
                Average_Price=("price", "mean")
            )
            .reset_index()
            .sort_values("Total_Listings", ascending=False)
        )

        st.dataframe(
            loc_summary,
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# TAB 2 - MARKET OVERVIEW
# =====================================================

with tabs[1]:

    st.markdown("### Market Distribution")

    left, right = st.columns(2)

    with left:

        if "room_type" in filtered.columns:

            room = filtered["room_type"].value_counts().reset_index()
            room.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room,
                names="Room Type",
                values="Listings",
                hole=0.55,
                color_discrete_sequence=COLORS,
                title="Property Types Distribution"
            )

            show_chart(fig, "room_pie")

    with right:

        if "neighbourhood_group" in filtered.columns:

            loc = (
                filtered["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            loc.columns = ["Location", "Listings"]

            fig = px.bar(
                loc,
                x="Location",
                y="Listings",
                color="Listings",
                color_continuous_scale="Teal",
                title="Listings by Neighbourhood Group"
            )

            fig.update_layout(coloraxis_showscale=False)
            show_chart(fig, "location_bar")

    left, right = st.columns(2)

    with left:

        price_data = filtered[
            filtered["price"].between(
                filtered["price"].quantile(.01),
                filtered["price"].quantile(.99)
            )
        ]

        fig = px.histogram(
            price_data,
            x="price",
            nbins=35,
            color_discrete_sequence=["#22D3C5"],
            title="Price Distribution"
        )

        show_chart(fig, "price_hist")

    with right:

        if "minimum_nights" in filtered.columns:

            nights = filtered[
                filtered["minimum_nights"].between(1, 60)
            ]

            fig = px.histogram(
                nights,
                x="minimum_nights",
                nbins=30,
                color_discrete_sequence=["#A78BFA"],
                title="Minimum Nights Distribution"
            )

            show_chart(fig, "nights_hist")


# =====================================================
# TAB 3 - PRICING ANALYTICS
# =====================================================

with tabs[2]:

    st.markdown("### Pricing Intelligence")

    left, right = st.columns(2)

    with left:

        if "room_type" in filtered.columns:

            fig = px.box(
                filtered,
                x="room_type",
                y="price",
                color="room_type",
                color_discrete_sequence=COLORS,
                title="Price Distribution by Room Type"
            )

            show_chart(fig, "price_box")

    with right:

        if "neighbourhood_group" in filtered.columns:

            average = (
                filtered.groupby("neighbourhood_group")["price"]
                .mean()
                .reset_index()
            )

            fig = px.bar(
                average,
                x="neighbourhood_group",
                y="price",
                color="price",
                color_continuous_scale="Teal",
                title="Average Price by Location"
            )

            fig.update_layout(coloraxis_showscale=False)
            show_chart(fig, "avg_price")

    if "service_fee" in filtered.columns:

        st.markdown("### Price and Service Fee Relationship")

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
                color="room_type" if "room_type" in scatter.columns else None,
                opacity=.65,
                color_discrete_sequence=COLORS,
                title="Listing Price vs Service Fee"
            )

            show_chart(fig, "fee_scatter")


# =====================================================
# TAB 4 - HOST INSIGHTS
# =====================================================

with tabs[3]:

    st.markdown("### Host Performance")

    if "host_id" in filtered.columns:

        top_hosts = (
            filtered.groupby("host_id")
            .size()
            .reset_index(name="Listings")
            .nlargest(15, "Listings")
        )

        fig = px.bar(
            top_hosts,
            x="host_id",
            y="Listings",
            color="Listings",
            color_continuous_scale="Teal",
            title="Top 15 Hosts by Listing Count"
        )

        fig.update_layout(coloraxis_showscale=False)
        show_chart(fig, "top_hosts")

    left, right = st.columns(2)

    with left:

        if "host_identity_verified" in filtered.columns:

            verify = (
                filtered["host_identity_verified"]
                .fillna("Unknown")
                .value_counts()
                .reset_index()
            )

            verify.columns = ["Verification", "Listings"]

            fig = px.pie(
                verify,
                names="Verification",
                values="Listings",
                hole=.55,
                color_discrete_sequence=COLORS,
                title="Host Verification Status"
            )

            show_chart(fig, "verify_pie")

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

            show_chart(fig, "verify_price")


# =====================================================
# TAB 5 - CUSTOMER REVIEWS
# =====================================================

with tabs[4]:

    st.markdown("### Customer Review Analysis")

    left, right = st.columns(2)

    with left:

        if "number_of_reviews" in filtered.columns:

            reviews = filtered.dropna(
                subset=["number_of_reviews"]
            )

            reviews = reviews[
                reviews["number_of_reviews"] <=
                reviews["number_of_reviews"].quantile(.99)
            ]

            fig = px.histogram(
                reviews,
                x="number_of_reviews",
                nbins=35,
                color_discrete_sequence=["#F59E0B"],
                title="Number of Reviews Distribution"
            )

            show_chart(fig, "reviews_hist")

    with right:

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
                color="Listings",
                color_continuous_scale="Sunset",
                title="Review Rating Distribution"
            )

            fig.update_layout(coloraxis_showscale=False)
            show_chart(fig, "rating_bar")

    if "room_type" in filtered.columns and "number_of_reviews" in filtered.columns:

        avg_reviews = (
            filtered.groupby("room_type")["number_of_reviews"]
            .mean()
            .reset_index()
        )

        fig = px.bar(
            avg_reviews,
            x="room_type",
            y="number_of_reviews",
            color="room_type",
            color_discrete_sequence=COLORS,
            title="Average Reviews by Room Type"
        )

        show_chart(fig, "room_reviews")


# =====================================================
# TAB 6 - AVAILABILITY
# =====================================================

with tabs[5]:

    st.markdown("### Availability & Booking Analysis")

    if "availability_365" in filtered.columns:

        left, right = st.columns(2)

        with left:

            fig = px.histogram(
                filtered,
                x="availability_365",
                nbins=35,
                color_discrete_sequence=["#22D3C5"],
                title="Availability Distribution"
            )

            show_chart(fig, "availability_hist")

        with right:

            if "room_type" in filtered.columns:

                available = (
                    filtered.groupby("room_type")["availability_365"]
                    .mean()
                    .reset_index()
                )

                fig = px.bar(
                    available,
                    x="room_type",
                    y="availability_365",
                    color="room_type",
                    color_discrete_sequence=COLORS,
                    title="Average Availability by Room Type"
                )

                show_chart(fig, "availability_room")

    if "instant_bookable" in filtered.columns:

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
            hole=.55,
            color_discrete_sequence=COLORS,
            title="Instant Booking Distribution"
        )

        show_chart(fig, "instant_pie")


# =====================================================
# TAB 7 - DATA EXPLORER
# =====================================================

with tabs[6]:

    st.markdown("### Explore Your Dataset")

    search = st.text_input("🔍 Search your dataset")

    display = filtered.copy()

    if search:

        columns = [
            c for c in [
                "listing_name",
                "neighbourhood",
                "neighbourhood_group",
                "host_name",
                "room_type"
            ] if c in display.columns
        ]

        if columns:

            mask = pd.Series(False, index=display.index)

            for col in columns:
                mask |= display[col].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                )

            display = display[mask]

    st.write(f"Records found: {len(display):,}")

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "⬇️ Download Filtered CSV",
        display.to_csv(index=False).encode("utf-8"),
        "Airbnb_Filtered_Data.csv",
        "text/csv"
    )

    st.markdown("### Missing Value Analysis")

    missing = (
        df.isnull()
        .sum()
        .reset_index()
    )

    missing.columns = ["Column", "Missing Values"]

    fig = px.bar(
        missing.nlargest(20, "Missing Values"),
        x="Column",
        y="Missing Values",
        color="Missing Values",
        color_continuous_scale="Sunset",
        title="Missing Values by Column"
    )

    fig.update_layout(coloraxis_showscale=False)
    show_chart(fig, "missing_chart")

    numeric = filtered.select_dtypes(include=np.number)

    if numeric.shape[1] >= 2:

        fig = px.imshow(
            numeric.corr(),
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            title="Correlation Heatmap",
            aspect="auto"
        )

        fig.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="white",
            height=550
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key="correlation_map"
        )


# =====================================================
# 10. FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:20px;color:#AFC5D7;">
    <h3 style="color:white;">AIRBNB LOCATION INTELLIGENCE</h3>
    <p>Interactive Maps | Business Analytics | Data Visualisation</p>
    <p>Built with Python, Streamlit and Plotly</p>
</div>
""", unsafe_allow_html=True)
