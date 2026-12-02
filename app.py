
import io
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# AIRBNB MARKET INTELLIGENCE DASHBOARD
# Main-page upload + main-page filters + horizontal tabs.
# No sidebar navigation, dropdowns, or controls.
# ============================================================

st.set_page_config(
    page_title="Airbnb | Market Intelligence",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --------------------------- Theme ---------------------------
THEME = {
    "bg": "#0B1220",
    "panel": "#121D2E",
    "panel2": "#19283D",
    "text": "#F3F6FA",
    "muted": "#A8B5C7",
    "accent": "#36C2B4",
    "accent2": "#8CA4FF",
    "border": "#2A3A52",
    "plot": "plotly_dark",
}

# ---------------------- Helper functions ---------------------
def normalize_headers(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    out.columns = [
        re.sub(
            r"_+",
            "_",
            re.sub(r"[^a-z0-9]+", "_", str(column).strip().lower()),
        ).strip("_")
        for column in out.columns
    ]
    return out


def parse_number(series: pd.Series) -> pd.Series:
    text = series.astype("string").str.strip()
    text = text.str.replace(r"[$,£€₹\s]", "", regex=True)
    text = text.str.replace(r"[^0-9.\-]", "", regex=True)
    return pd.to_numeric(text, errors="coerce")


def find_column(frame: pd.DataFrame, aliases: list[str]) -> str | None:
    for candidate in aliases:
        if candidate in frame.columns:
            return candidate
    return None


@st.cache_data(show_spinner=False, max_entries=3)
def read_uploaded_csv(file_bytes: bytes) -> pd.DataFrame:
    try:
        return pd.read_csv(
            io.BytesIO(file_bytes),
            low_memory=False,
            encoding="utf-8-sig",
        )
    except UnicodeDecodeError:
        return pd.read_csv(
            io.BytesIO(file_bytes),
            low_memory=False,
            encoding="latin-1",
        )


def money(value) -> str:
    return "—" if pd.isna(value) else f"${value:,.0f}"


def fmt_num(value, decimals=0) -> str:
    return "—" if pd.isna(value) else f"{value:,.{decimals}f}"


def chart_style(fig, height=390):
    fig.update_layout(
        template=THEME["plot"],
        height=height,
        margin=dict(l=18, r=18, t=58, b=22),
        font=dict(
            family="Inter, Arial, sans-serif",
            color=THEME["text"],
            size=12
        ),
        title=dict(
            font=dict(size=17, color=THEME["text"]),
            x=0.02,
            xanchor="left"
        ),
        paper_bgcolor=THEME["panel"],
        plot_bgcolor=THEME["panel"],
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hoverlabel=dict(
            bgcolor=THEME["panel2"],
            font_color=THEME["text"]
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=THEME["border"]
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=THEME["border"],
        zeroline=False
    )
    return fig


def show_chart(fig, height=390, key=None):
    chart_style(fig, height)
    st.plotly_chart(
        fig,
        width="stretch",
        config={
            "displaylogo": False,
            "responsive": True
        },
        key=key,
    )


def metric_row(items):
    columns = st.columns(len(items))
    for column, (label, value, help_text) in zip(columns, items):
        with column:
            st.metric(label, value, help=help_text)


def section_title(title, subtitle=""):
    st.markdown(
        "<div class='eyebrow'>AIRBNB MARKET INTELLIGENCE</div>",
        unsafe_allow_html=True
    )
    st.markdown(f"## {title}")
    if subtitle:
        st.caption(subtitle)


def empty_message(message):
    st.info(message)


def download_csv(label, frame, filename, key):
    st.download_button(
        label,
        data=frame.to_csv(index=False).encode("utf-8-sig"),
        file_name=filename,
        mime="text/csv",
        width="stretch",
        key=key,
    )


def grouped_mean(frame, group_col, value_col, name="Average"):
    if not group_col or not value_col:
        return pd.DataFrame()
    valid = frame[[group_col, value_col]].dropna()
    if valid.empty:
        return pd.DataFrame()
    return (
        valid.groupby(group_col)[value_col]
        .mean()
        .sort_values(ascending=False)
        .rename(name)
        .reset_index()
    )


def render_insight(title, detail):
    # Native Streamlit elements: no raw HTML or code in Insights.
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.write(detail)


# ------------------------ Column aliases ----------------------
ALIASES = {
    "listing_id": ["id", "listing_id"],
    "listing_name": ["name", "listing_name"],
    "host_id": ["host_id"],
    "host_name": ["host_name"],
    "host_verified": ["host_identity_verified", "host_verified"],
    "borough": ["neighbourhood_group", "neighborhood_group", "borough"],
    "neighbourhood": ["neighbourhood", "neighborhood", "area"],
    "latitude": ["lat", "latitude"],
    "longitude": ["long", "longitude", "lng"],
    "country": ["country"],
    "instant_bookable": ["instant_bookable"],
    "cancellation_policy": ["cancellation_policy"],
    "room_type": ["room_type", "property_type"],
    "construction_year": ["construction_year", "year_built"],
    "price": ["price", "nightly_price"],
    "service_fee": ["service_fee"],
    "minimum_nights": ["minimum_nights", "min_nights"],
    "number_of_reviews": ["number_of_reviews", "reviews_count"],
    "last_review": ["last_review", "review_date"],
    "reviews_per_month": ["reviews_per_month"],
    "rating": ["review_rate_number", "review_rating", "rating"],
    "host_listing_count": [
        "calculated_host_listings_count",
        "host_listings_count"
    ],
    "availability": [
        "availability_365",
        "availability_days",
        "availability"
    ],
    "house_rules": ["house_rules"],
    "license": ["license"],
}


# ============================================================
# 1. CSS / UI
# ============================================================

st.markdown(
f"""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap'
);

.stApp {{
    background:{THEME['bg']};
    color:{THEME['text']};
    font-family:'DM Sans',Arial,sans-serif;
}}

[data-testid="stHeader"] {{
    background:transparent;
}}

[data-testid="stSidebar"],
[data-testid="collapsedControl"] {{
    display:none !important;
}}

.block-container {{
    max-width:1600px;
    padding-top:1.15rem;
    padding-bottom:3rem;
}}

h1,h2,h3,h4 {{
    color:{THEME['text']} !important;
    font-family:'Manrope',Arial,sans-serif;
}}

p, label, .stCaption {{
    color:{THEME['muted']};
}}

.eyebrow {{
    color:{THEME['accent']};
    font-size:.68rem;
    font-weight:800;
    letter-spacing:.17em;
    margin-top:.4rem;
}}

.hero {{
    padding:34px 36px;
    border-radius:22px;
    margin:0 0 22px 0;
    border:1px solid {THEME['border']};
    background:
        linear-gradient(
            100deg,
            rgba(7,18,31,.91),
            rgba(7,18,31,.72)
        ),
        url(
        'https://images.unsplash.com/photo-1511818966892-d7d671e672a2?auto=format&fit=crop&w=1800&q=85'
        ) center/cover;
    box-shadow:0 18px 50px rgba(0,0,0,.16);
}}

.hero-kicker {{
    color:{THEME['accent']};
    font-size:.72rem;
    letter-spacing:.19em;
    font-weight:800;
}}

.hero h1 {{
    color:#fff !important;
    font-size:clamp(1.9rem,3vw,2.75rem);
    margin:.55rem 0 .55rem;
    line-height:1.14;
}}

.hero p {{
    color:#E5EDF5 !important;
    font-size:.98rem;
    max-width:900px;
    margin:0;
}}

.hero-pills {{
    display:flex;
    flex-wrap:wrap;
    gap:8px;
    margin-top:17px;
}}

.hero-pill {{
    color:#F7FAFC;
    background:rgba(255,255,255,.10);
    border:1px solid rgba(255,255,255,.24);
    border-radius:999px;
    padding:6px 11px;
    font-size:.74rem;
}}

.upload-panel {{
    background:{THEME['panel']};
    border:1px solid {THEME['border']};
    border-radius:17px;
    padding:16px 18px 8px;
}}

.filter-panel {{
    background:{THEME['panel']};
    border:1px solid {THEME['border']};
    border-radius:17px;
    padding:15px 18px;
    margin:12px 0 18px;
}}

div[data-testid="stMetric"] {{
    background:{THEME['panel']};
    border:1px solid {THEME['border']};
    border-radius:15px;
    padding:15px 16px;
    min-height:108px;
    box-shadow:0 7px 22px rgba(0,0,0,.06);
}}

div[data-testid="stMetricLabel"] p {{
    color:{THEME['muted']} !important;
    font-size:.73rem;
    font-weight:700;
    letter-spacing:.04em;
}}

div[data-testid="stMetricValue"] {{
    color:{THEME['text']} !important;
    font-family:'Manrope',Arial,sans-serif;
}}

div[data-testid="stPlotlyChart"] {{
    background:{THEME['panel']};
    border:1px solid {THEME['border']};
    border-radius:15px;
    padding:7px;
}}

div[data-testid="stDataFrame"] {{
    border:1px solid {THEME['border']};
    border-radius:12px;
    overflow:hidden;
}}

/* Main-page uploader and filter controls */

[data-testid="stFileUploaderDropzone"] {{
    background:{THEME['panel2']} !important;
    border:1px dashed {THEME['accent']} !important;
}}

[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploader"] small {{
    color:{THEME['text']} !important;
}}

[data-baseweb="select"] > div {{
    background:{THEME['panel2']} !important;
    border-color:{THEME['border']} !important;
    color:{THEME['text']} !important;
}}

[data-baseweb="select"] *,
[data-baseweb="popover"] * {{
    color:{THEME['text']} !important;
}}

input, textarea {{
    background:{THEME['panel2']} !important;
    color:{THEME['text']} !important;
    border-color:{THEME['border']} !important;
}}

/* Horizontal top navigation only */

div[data-baseweb="tab-list"] {{
    gap:6px;
    background:{THEME['panel']};
    border:1px solid {THEME['border']};
    border-radius:14px;
    padding:8px;
}}

button[data-baseweb="tab"] {{
    white-space:nowrap;
    border-radius:9px;
    padding:9px 13px;
    color:{THEME['muted']};
}}

button[data-baseweb="tab"] * {{
    color:inherit !important;
}}

button[data-baseweb="tab"][aria-selected="true"] {{
    background:{THEME['accent']};
    color:#071B25 !important;
    font-weight:800;
}}

button[data-baseweb="tab"][aria-selected="true"] * {{
    color:#071B25 !important;
}}

.stButton button,
.stDownloadButton button {{
    border-radius:10px;
    font-weight:700;
}}

hr {{
    border-color:{THEME['border']};
}}

@media(max-width:760px) {{
    .hero {{
        padding:24px 20px;
    }}

    .block-container {{
        padding-left:1rem;
        padding-right:1rem;
    }}
}}

</style>
""",
unsafe_allow_html=True)


# ============================================================
# 2. MAIN-PAGE CSV UPLOAD
# ============================================================

st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">AIRBNB MARKET INTELLIGENCE</div>
      <h1>Airbnb Market Intelligence</h1>
      <p>
        Explore listing locations, nightly prices, host performance,
        guest reviews and availability in one professional
        analytics workspace.
      </p>
      <div class="hero-pills">
        <span class="hero-pill">📍 Location insights</span>
        <span class="hero-pill">💰 Pricing analytics</span>
        <span class="hero-pill">⭐ Guest experience</span>
        <span class="hero-pill">📊 Interactive reports</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container(border=True):

    st.markdown("### 📂 Upload your Airbnb dataset")

    st.caption(
        "This upload section is on the main dashboard—not hidden in a sidebar."
    )

    uploaded_file = st.file_uploader(
        "Choose CSV file",
        type=["csv"],
        key="main_airbnb_upload",
        help="Select Airbnb_Open_Data(1).csv from your computer.",
    )

    if uploaded_file is not None:

        st.success(
            f"Selected file: {uploaded_file.name} · "
            f"{uploaded_file.size / (1024 * 1024):.1f} MB"
        )


# Automatically check common local project folders if no upload.
source_name = None
raw = None

if uploaded_file is not None:

    try:
        raw = read_uploaded_csv(uploaded_file.getvalue())
        source_name = uploaded_file.name

    except Exception as exc:

        st.error(
            f"Could not read this CSV file. Please check the file format. Details: {exc}"
        )
        st.stop()

else:

    candidates = [
        Path("Airbnb_Open_Data(1).csv"),
        Path("Airbnb_Open_Data.csv"),
        Path("Datasets/Airbnb_Open_Data(1).csv"),
        Path("Datasets/Airbnb_Open_Data.csv"),
        Path("../Datasets/Airbnb_Open_Data(1).csv"),
        Path("../Datasets/Airbnb_Open_Data.csv"),
        Path("files/Airbnb_Open_Data(1).csv"),
    ]

    local_path = next(
        (p for p in candidates if p.is_file()),
        None
    )

    if local_path is not None:

        try:
            raw = read_uploaded_csv(local_path.read_bytes())
            source_name = local_path.name
            st.success(
                f"Using dataset found in project folder: {source_name}"
            )

        except Exception as exc:

            st.error(
                f"Could not read {local_path.name}: {exc}"
            )
            st.stop()


if raw is None:

    st.info(
        "Upload your Airbnb CSV in the section above. "
        "The dashboard will appear here after the file is loaded."
    )
    st.stop()


if raw.empty or len(raw.columns) == 0:

    st.error(
        "The selected CSV is empty or contains no readable columns."
    )
    st.stop()


# ============================================================
# 3. DATASET INSPECTION AND CLEANING
# ============================================================

original = raw.copy()
data = normalize_headers(raw)

# Detect source columns dynamically.
COL = {
    role: find_column(data, candidates)
    for role, candidates in ALIASES.items()
}

numeric_roles = [
    "latitude",
    "longitude",
    "construction_year",
    "price",
    "service_fee",
    "minimum_nights",
    "number_of_reviews",
    "reviews_per_month",
    "rating",
    "host_listing_count",
    "availability",
]

for role in numeric_roles:

    c = COL.get(role)

    if c:
        data[c] = parse_number(data[c])


if COL.get("last_review"):

    data[COL["last_review"]] = pd.to_datetime(
        data[COL["last_review"]],
        errors="coerce"
    )


for c in data.select_dtypes(
    include=["object", "string"]
).columns:

    data[c] = (
        data[c]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )


# Correct known spelling variations.
if COL.get("borough"):

    c = COL["borough"]

    data[c] = data[c].replace({
        "manhatan": "Manhattan",
        "Manhatan": "Manhattan",
        "brookln": "Brooklyn",
        "Brookln": "Brooklyn",
    })


# Remove exact duplicates from analytical data only.
# The original data remains untouched for quality reporting.
cleaned = data.loc[
    ~original.duplicated(keep="first")
].copy()


# Fill selected missing categorical values only.
# Do not invent or impute numeric values.
for role, label in {
    "listing_name": "Unknown Listing",
    "host_name": "Unknown Host",
    "host_verified": "Unknown",
    "borough": "Unknown",
    "neighbourhood": "Unknown",
    "room_type": "Unknown",
    "instant_bookable": "Unknown",
    "cancellation_policy": "Unknown",
}.items():

    c = COL.get(role)

    if c and c in cleaned.columns:

        cleaned[c] = cleaned[c].fillna(label)


# ============================================================
# 4. MAIN-PAGE FILTERS
# ============================================================

filtered = cleaned.copy()

with st.container(border=True):

    st.markdown("### 🎛️ Explore and filter the data")

    st.caption(
        "These filters update the KPIs, charts, tables and business insights below."
    )

    filter_cols = st.columns(4)

    with filter_cols[0]:

        borough_col = COL.get("borough")

        if borough_col:

            choices = sorted(
                cleaned[borough_col]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_borough = st.multiselect(
                "Neighbourhood group",
                choices,
                default=choices,
                key="main_filter_borough"
            )

            filtered = filtered[
                filtered[borough_col].astype(str).isin(selected_borough)
            ]

        else:

            st.caption("Neighbourhood group: not available")


    with filter_cols[1]:

        room_col = COL.get("room_type")

        if room_col:

            choices = sorted(
                cleaned[room_col]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_room = st.multiselect(
                "Room type",
                choices,
                default=choices,
                key="main_filter_room"
            )

            filtered = filtered[
                filtered[room_col].astype(str).isin(selected_room)
            ]

        else:

            st.caption("Room type: not available")


    with filter_cols[2]:

        verified_col = COL.get("host_verified")

        if verified_col:

            choices = sorted(
                cleaned[verified_col]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_verified = st.multiselect(
                "Host verification",
                choices,
                default=choices,
                key="main_filter_verified"
            )

            filtered = filtered[
                filtered[verified_col].astype(str).isin(selected_verified)
            ]

        else:

            st.caption("Host verification: not available")


    with filter_cols[3]:

        cancellation_col = COL.get("cancellation_policy")

        if cancellation_col:

            choices = sorted(
                cleaned[cancellation_col]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )

            selected_cancel = st.multiselect(
                "Cancellation policy",
                choices,
                default=choices,
                key="main_filter_cancel"
            )

            filtered = filtered[
                filtered[cancellation_col].astype(str).isin(selected_cancel)
            ]

        else:

            st.caption("Cancellation policy: not available")


    # Price slider is on the main page.
    price_col = COL.get("price")

    if price_col and cleaned[price_col].notna().any():

        pmin = float(cleaned[price_col].min())
        pmax = float(cleaned[price_col].max())

        if pmin < pmax:

            st.markdown("**Nightly price range**")

            price_range = st.slider(
                "Select a nightly price interval ($)",
                min_value=pmin,
                max_value=pmax,
                value=(pmin, pmax),
                key="main_filter_price",
            )

            filtered = filtered[
                filtered[price_col].isna()
                | filtered[price_col].between(
                    price_range[0],
                    price_range[1]
                )
            ]


    # Date filter is available only when valid review dates exist.
    date_col = COL.get("last_review")

    if date_col:

        valid_dates = cleaned[date_col].dropna()

        if len(valid_dates) > 1:

            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()

            date_cols = st.columns([1, 3])

            with date_cols[0]:

                use_date_filter = st.checkbox(
                    "Filter by last review date",
                    value=False,
                    key="use_review_date_filter"
                )

            if use_date_filter:

                chosen_dates = st.date_input(
                    "Review date interval",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    key="main_filter_dates",
                )

                if (
                    isinstance(chosen_dates, (tuple, list))
                    and len(chosen_dates) == 2
                ):

                    start_date, end_date = chosen_dates

                    filtered = filtered[
                        filtered[date_col].isna()
                        | filtered[date_col].dt.date.between(
                            start_date,
                            end_date
                        )
                    ]


    st.caption(
        f"Showing {len(filtered):,} of {len(cleaned):,} non-duplicate records."
    )


if filtered.empty:

    st.warning(
        "No records match these filters. Widen or clear the selections above."
    )

    st.stop()


# ============================================================
# 5. COMMON METRICS
# ============================================================

price_col = COL.get("price")
room_col = COL.get("room_type")
borough_col = COL.get("borough")
neighbourhood_col = COL.get("neighbourhood")
host_id_col = COL.get("host_id")
host_name_col = COL.get("host_name")
reviews_col = COL.get("number_of_reviews")
rating_col = COL.get("rating")
last_review_col = COL.get("last_review")
availability_col = COL.get("availability")
minimum_nights_col = COL.get("minimum_nights")
lat_col = COL.get("latitude")
lon_col = COL.get("longitude")

avg_price = (
    filtered[price_col].mean()
    if price_col else np.nan
)

unique_hosts = (
    filtered[host_id_col].nunique()
    if host_id_col else np.nan
)

total_reviews = (
    filtered[reviews_col].sum(min_count=1)
    if reviews_col else np.nan
)

avg_rating = (
    filtered[rating_col].mean()
    if rating_col else np.nan
)


# ============================================================
# 6. HORIZONTAL NAVIGATION TABS
# ============================================================

tabs = st.tabs([
    "📊 Overview",
    "🗺️ Location",
    "💰 Pricing",
    "🧑‍💼 Hosts",
    "⭐ Reviews",
    "📅 Availability",
    "🔎 Data Explorer",
    "🧹 Data Quality",
    "💡 Insights",
])


# ============================================================
# TAB 1: OVERVIEW
# ============================================================

with tabs[0]:

    section_title(
        "Executive overview",
        "A quick view of the selected Airbnb market."
    )

    metric_row([
        (
            "TOTAL LISTINGS",
            f"{len(filtered):,}",
            "Non-duplicate listings after filters"
        ),
        (
            "AVERAGE NIGHTLY PRICE",
            money(avg_price),
            "Mean of valid price values"
        ),
        (
            "UNIQUE HOSTS",
            fmt_num(unique_hosts),
            "Distinct host IDs"
        ),
        (
            "TOTAL REVIEWS",
            fmt_num(total_reviews),
            "Sum of listing review counts"
        ),
        (
            "AVERAGE RATING",
            f"{avg_rating:.2f} / 5"
            if pd.notna(avg_rating) else "—",
            "Average recorded rating"
        ),
    ])


    c1, c2 = st.columns(2)

    with c1:

        if room_col:

            mix = (
                filtered[room_col]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Room type")
                .reset_index(name="Listings")
            )

            fig = px.pie(
                mix,
                names="Room type",
                values="Listings",
                hole=0.62,
                title="Listing mix by room type",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent+label"
            )

            show_chart(
                fig,
                390,
                "overview_room_mix"
            )

        else:

            empty_message(
                "Room type information is not available in this file."
            )


    with c2:

        if borough_col:

            mix = (
                filtered[borough_col]
                .fillna("Unknown")
                .value_counts()
                .sort_values()
                .reset_index()
            )

            mix.columns = [
                "Neighbourhood group",
                "Listings"
            ]

            fig = px.bar(
                mix,
                x="Listings",
                y="Neighbourhood group",
                orientation="h",
                title="Listings by neighbourhood group",
                color="Listings",
                color_continuous_scale="Tealgrn",
                text="Listings"
            )

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            show_chart(
                fig,
                390,
                "overview_borough"
            )

        else:

            empty_message(
                "Neighbourhood group information is not available."
            )


    c1, c2 = st.columns(2)

    with c1:

        if price_col and filtered[price_col].notna().any():

            fig = px.histogram(
                filtered.dropna(subset=[price_col]),
                x=price_col,
                nbins=45,
                marginal="box",
                title="Nightly price distribution",
                color_discrete_sequence=[THEME["accent"]]
            )

            fig.update_xaxes(
                title="Nightly price (USD)"
            )

            fig.update_yaxes(
                title="Number of listings"
            )

            show_chart(
                fig,
                390,
                "overview_price"
            )

        else:

            empty_message(
                "There are no valid price values to plot."
            )


    with c2:

        if reviews_col and filtered[reviews_col].notna().any():

            fig = px.histogram(
                filtered.dropna(subset=[reviews_col]),
                x=reviews_col,
                nbins=40,
                title="Review count distribution",
                color_discrete_sequence=[THEME["accent2"]]
            )

            fig.update_xaxes(
                title="Number of reviews"
            )

            fig.update_yaxes(
                title="Number of listings"
            )

            show_chart(
                fig,
                390,
                "overview_reviews"
            )

        else:

            empty_message(
                "Review count information is not available."
            )


# ============================================================
# TAB 2: LOCATION
# ============================================================

with tabs[1]:

    section_title(
        "Location intelligence",
        "Explore listing density and compare neighbourhood performance."
    )

    if lat_col and lon_col:

        map_data = filtered.dropna(
            subset=[lat_col, lon_col]
        ).copy()

        map_data = map_data[
            map_data[lat_col].between(-90, 90)
            & map_data[lon_col].between(-180, 180)
        ]

        if not map_data.empty:

            if len(map_data) > 12000:

                map_data = map_data.sample(
                    12000,
                    random_state=42
                )

            hover_cols = [
                c for c in [
                    room_col,
                    borough_col,
                    neighbourhood_col,
                    price_col,
                    reviews_col
                ]
                if c and c in map_data.columns
            ]

            colour_col = (
                room_col
                if room_col
                else borough_col
            )

            fig = px.scatter_map(
                map_data,
                lat=lat_col,
                lon=lon_col,
                color=colour_col if colour_col else None,
                hover_name=(
                    COL.get("listing_name")
                    if COL.get("listing_name") else None
                ),
                hover_data=hover_cols,
                zoom=9,
                map_style="carto-positron",
                title="Interactive Airbnb listing map",
                color_discrete_sequence=px.colors.qualitative.Set2,
            )

            fig.update_layout(
                height=600,
                margin=dict(l=5, r=5, t=55, b=5)
            )

            st.plotly_chart(
                fig,
                width="stretch",
                config={
                    "displaylogo": False,
                    "scrollZoom": True
                },
                key="listing_map"
            )

            st.caption(
                f"Map displays {len(map_data):,} valid locations "
                "(maximum 12,000 points for browser performance)."
            )

        else:

            empty_message(
                "No valid latitude and longitude values remain after filtering."
            )

    else:

        empty_message(
            "A map needs latitude and longitude columns. "
            "These were not detected in this upload."
        )


    c1, c2 = st.columns(2)

    with c1:

        if borough_col:

            counts = (
                filtered[borough_col]
                .fillna("Unknown")
                .value_counts()
                .head(12)
                .sort_values()
                .reset_index()
            )

            counts.columns = [
                "Neighbourhood group",
                "Listings"
            ]

            fig = px.bar(
                counts,
                x="Listings",
                y="Neighbourhood group",
                orientation="h",
                title="Top neighbourhood groups",
                color="Listings",
                color_continuous_scale="Tealgrn"
            )

            show_chart(
                fig,
                430,
                "location_groups"
            )

        else:

            empty_message(
                "Neighbourhood group is unavailable."
            )


    with c2:

        if neighbourhood_col:

            counts = (
                filtered[neighbourhood_col]
                .fillna("Unknown")
                .value_counts()
                .head(15)
                .sort_values()
                .reset_index()
            )

            counts.columns = [
                "Neighbourhood",
                "Listings"
            ]

            fig = px.bar(
                counts,
                x="Listings",
                y="Neighbourhood",
                orientation="h",
                title="Top 15 neighbourhoods",
                color="Listings",
                color_continuous_scale="Blues"
            )

            show_chart(
                fig,
                430,
                "location_neighbourhoods"
            )

        else:

            empty_message(
                "Neighbourhood is unavailable."
            )


    if borough_col and price_col:

        area_price = grouped_mean(
            filtered,
            borough_col,
            price_col,
            "Average price"
        )

        if not area_price.empty:

            fig = px.bar(
                area_price.sort_values("Average price"),
                x="Average price",
                y=borough_col,
                orientation="h",
                title="Average nightly price by neighbourhood group",
                color="Average price",
                color_continuous_scale="Sunset"
            )

            show_chart(
                fig,
                390,
                "location_area_price"
            )


# ============================================================
# TAB 3: PRICING
# ============================================================

with tabs[2]:

    section_title(
        "Pricing intelligence",
        "Understand nightly price levels, variation and differences by area."
    )

    if price_col and filtered[price_col].notna().any():

        price_data = filtered.dropna(
            subset=[price_col]
        )

        q1 = price_data[price_col].quantile(.25)
        median = price_data[price_col].median()
        q3 = price_data[price_col].quantile(.75)

        metric_row([
            (
                "AVERAGE PRICE",
                money(price_data[price_col].mean()),
                "Mean nightly price"
            ),
            (
                "MEDIAN PRICE",
                money(median),
                "Middle value of nightly prices"
            ),
            (
                "LOWEST PRICE",
                money(price_data[price_col].min()),
                "Lowest valid price"
            ),
            (
                "HIGHEST PRICE",
                money(price_data[price_col].max()),
                "Highest valid price"
            ),
            (
                "MIDDLE 50%",
                f"{money(q1)} – {money(q3)}",
                "25th to 75th percentile range"
            ),
        ])


        c1, c2 = st.columns(2)

        with c1:

            fig = px.histogram(
                price_data,
                x=price_col,
                nbins=50,
                marginal="box",
                title="Nightly price distribution",
                color_discrete_sequence=[THEME["accent"]]
            )

            fig.update_xaxes(
                title="Nightly price (USD)"
            )

            show_chart(
                fig,
                410,
                "pricing_hist"
            )


        with c2:

            if room_col:

                fig = px.box(
                    price_data,
                    x=room_col,
                    y=price_col,
                    color=room_col,
                    title="Nightly price by room type",
                    points="outliers"
                )

                show_chart(
                    fig,
                    410,
                    "pricing_box"
                )

            else:

                empty_message(
                    "Room type pricing comparison is unavailable."
                )


        if borough_col:

            area = grouped_mean(
                price_data,
                borough_col,
                price_col,
                "Average price"
            )

            if not area.empty:

                fig = px.bar(
                    area.sort_values("Average price"),
                    x=borough_col,
                    y="Average price",
                    color="Average price",
                    title="Average price by neighbourhood group",
                    color_continuous_scale="Blues"
                )

                show_chart(
                    fig,
                    390,
                    "pricing_area"
                )


        if room_col:

            room_avg = grouped_mean(
                price_data,
                room_col,
                price_col,
                "Average price"
            )

            if not room_avg.empty:

                fig = px.bar(
                    room_avg,
                    x=room_col,
                    y="Average price",
                    color=room_col,
                    title="Average nightly price by room type"
                )

                show_chart(
                    fig,
                    370,
                    "pricing_room"
                )


        service_col = COL.get("service_fee")

        if service_col:

            scatter = filtered[
                [price_col, service_col]
                + ([room_col] if room_col else [])
            ].dropna().copy()

            if len(scatter) > 6000:

                scatter = scatter.sample(
                    6000,
                    random_state=42
                )

            if not scatter.empty:

                fig = px.scatter(
                    scatter,
                    x=price_col,
                    y=service_col,
                    color=room_col if room_col else None,
                    opacity=.55,
                    render_mode="webgl",
                    title="Nightly price vs service fee",
                    labels={
                        price_col: "Nightly price (USD)",
                        service_col: "Service fee (USD)"
                    }
                )

                show_chart(
                    fig,
                    390,
                    "pricing_scatter"
                )


        if borough_col:

            st.markdown("#### Neighbourhood pricing summary")

            summary = (
                price_data.groupby(borough_col)[price_col]
                .agg(
                    Listings="count",
                    Average="mean",
                    Median="median",
                    Minimum="min",
                    Maximum="max"
                )
                .reset_index()
                .sort_values("Average", ascending=False)
            )

            st.dataframe(
                summary.round(2),
                width="stretch",
                hide_index=True
            )

    else:

        empty_message(
            "A usable numeric price column was not found in the uploaded data."
        )


# ============================================================
# TAB 4: HOSTS
# ============================================================

with tabs[3]:

    section_title(
        "Host performance",
        "Explore host portfolio size, verification and listing-level results."
    )

    if host_id_col:

        aggregations = {
            "Listings": (host_id_col, "size")
        }

        if price_col:
            aggregations["Average price"] = (
                price_col,
                "mean"
            )

        if reviews_col:
            aggregations["Total reviews"] = (
                reviews_col,
                "sum"
            )

        if rating_col:
            aggregations["Average rating"] = (
                rating_col,
                "mean"
            )

        host_summary = (
            filtered.groupby(
                host_id_col,
                dropna=False
            )
            .agg(**aggregations)
            .reset_index()
        )

        host_summary = host_summary.sort_values(
            "Listings",
            ascending=False
        )

        metric_row([
            (
                "UNIQUE HOSTS",
                f"{filtered[host_id_col].nunique():,}",
                "Distinct host IDs"
            ),
            (
                "MULTI-LISTING HOSTS",
                f"{int((host_summary['Listings'] > 1).sum()):,}",
                "Hosts with more than one listing"
            ),
            (
                "LARGEST PORTFOLIO",
                f"{int(host_summary['Listings'].max()):,}"
                if not host_summary.empty else "—",
                "Largest host listing count"
            ),
        ])


        top_hosts = host_summary.head(15).copy()

        if host_name_col:

            # Fast name lookup instead of a Python lambda for every host.
            names = (
                filtered[[host_id_col, host_name_col]]
                .dropna(subset=[host_id_col, host_name_col])
                .drop_duplicates(
                    subset=[host_id_col],
                    keep="first"
                )
            )

            top_hosts = top_hosts.merge(
                names,
                on=host_id_col,
                how="left"
            )

            top_hosts["Host label"] = (
                top_hosts[host_name_col]
                .fillna("Unknown")
                .astype(str)
                + " · "
                + top_hosts[host_id_col].astype(str)
            )

        else:

            top_hosts["Host label"] = (
                top_hosts[host_id_col].astype(str)
            )


        fig = px.bar(
            top_hosts,
            x="Listings",
            y="Host label",
            orientation="h",
            title="Top 15 hosts by number of listings",
            color="Listings",
            color_continuous_scale="Tealgrn"
        )

        fig.update_layout(
            yaxis={"categoryorder": "total ascending"}
        )

        show_chart(
            fig,
            480,
            "host_top"
        )


        if "Average price" in host_summary.columns:

            high_price_hosts = (
                host_summary[
                    host_summary["Listings"] >= 2
                ]
                .nlargest(15, "Average price")
            )

            if not high_price_hosts.empty:

                fig = px.bar(
                    high_price_hosts,
                    x="Average price",
                    y=host_id_col,
                    orientation="h",
                    title="Highest average prices among multi-listing hosts",
                    color="Average price",
                    color_continuous_scale="Sunset"
                )

                show_chart(
                    fig,
                    410,
                    "host_price"
                )


        st.markdown("#### Host portfolio summary")

        st.dataframe(
            host_summary.head(100).round(2),
            width="stretch",
            hide_index=True
        )

    else:

        empty_message(
            "Host analysis needs a host ID column. "
            "No compatible host ID was detected."
        )


    verified_col = COL.get("host_verified")

    if verified_col:

        c1, c2 = st.columns(2)

        with c1:

            counts = (
                filtered[verified_col]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Verification")
                .reset_index(name="Listings")
            )

            fig = px.pie(
                counts,
                names="Verification",
                values="Listings",
                hole=.6,
                title="Host verification mix",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            show_chart(
                fig,
                360,
                "host_verification"
            )

        with c2:

            if price_col:

                avg = grouped_mean(
                    filtered,
                    verified_col,
                    price_col,
                    "Average price"
                )

                if not avg.empty:

                    fig = px.bar(
                        avg,
                        x=verified_col,
                        y="Average price",
                        color=verified_col,
                        title="Average price by verification status"
                    )

                    show_chart(
                        fig,
                        360,
                        "host_verification_price"
                    )


# ============================================================
# TAB 5: REVIEWS
# ============================================================

with tabs[4]:

    section_title(
        "Guest reviews & ratings",
        "Understand review volume, rating distribution and review activity over time."
    )

    if reviews_col:

        total = filtered[reviews_col].sum(
            min_count=1
        )

        average = filtered[reviews_col].mean()

        reviewed_count = int(
            (filtered[reviews_col] > 0).sum()
        )

        cards = [
            (
                "TOTAL REVIEWS",
                fmt_num(total),
                "Sum of listing review counts"
            ),
            (
                "AVG. REVIEWS / LISTING",
                fmt_num(average, 1),
                "Mean review count per listing"
            ),
            (
                "LISTINGS WITH REVIEWS",
                f"{reviewed_count:,}",
                "Listings with at least one review"
            ),
        ]

        if rating_col:

            cards.append((
                "AVERAGE RATING",
                f"{filtered[rating_col].mean():.2f} / 5"
                if filtered[rating_col].notna().any()
                else "—",
                "Mean available rating"
            ))

        metric_row(cards)


        c1, c2 = st.columns(2)

        with c1:

            fig = px.histogram(
                filtered.dropna(subset=[reviews_col]),
                x=reviews_col,
                nbins=45,
                title="Number of reviews per listing",
                color_discrete_sequence=[THEME["accent"]]
            )

            show_chart(
                fig,
                390,
                "reviews_hist"
            )


        with c2:

            if rating_col:

                counts = (
                    filtered[rating_col]
                    .dropna()
                    .value_counts()
                    .sort_index()
                    .rename_axis("Rating")
                    .reset_index(name="Listings")
                )

                fig = px.bar(
                    counts,
                    x="Rating",
                    y="Listings",
                    title="Rating distribution",
                    color="Rating",
                    color_continuous_scale="Tealgrn"
                )

                show_chart(
                    fig,
                    390,
                    "reviews_rating"
                )

            else:

                empty_message(
                    "No rating field was detected in this upload."
                )


        if room_col:

            room_reviews = grouped_mean(
                filtered,
                room_col,
                reviews_col,
                "Average reviews"
            )

            if not room_reviews.empty:

                fig = px.bar(
                    room_reviews,
                    x=room_col,
                    y="Average reviews",
                    color=room_col,
                    title="Average reviews by room type"
                )

                show_chart(
                    fig,
                    370,
                    "reviews_room"
                )


        rpm_col = COL.get("reviews_per_month")

        if rpm_col:

            rpm = filtered.dropna(
                subset=[rpm_col]
            )

            if not rpm.empty:

                fig = px.histogram(
                    rpm,
                    x=rpm_col,
                    nbins=40,
                    title="Reviews per month distribution",
                    color_discrete_sequence=[THEME["accent2"]]
                )

                show_chart(
                    fig,
                    370,
                    "reviews_per_month"
                )


        if last_review_col:

            dates = filtered.dropna(
                subset=[last_review_col]
            ).copy()

            # Future dates remain visible in data quality,
            # but are excluded from the review trend.
            dates = dates[
                dates[last_review_col]
                <= pd.Timestamp.today().normalize()
            ]

            if not dates.empty:

                dates["Review month"] = (
                    dates[last_review_col]
                    .dt.to_period("M")
                    .dt.to_timestamp()
                )

                trend = (
                    dates.groupby("Review month")
                    .size()
                    .reset_index(name="Listings reviewed")
                )

                fig = px.line(
                    trend,
                    x="Review month",
                    y="Listings reviewed",
                    markers=True,
                    title="Listings by last-review month",
                    color_discrete_sequence=[THEME["accent"]]
                )

                show_chart(
                    fig,
                    400,
                    "reviews_timeline"
                )

    else:

        empty_message(
            "Review analysis needs a number-of-reviews column."
        )


# ============================================================
# TAB 6: AVAILABILITY
# ============================================================

with tabs[5]:

    section_title(
        "Availability & stay patterns",
        "Explore availability, minimum nights and instant-booking patterns."
    )

    if availability_col:

        availability = filtered[availability_col].dropna()

        valid = availability[
            availability.between(0, 365)
        ]

        metric_row([
            (
                "AVG. AVAILABLE DAYS",
                fmt_num(valid.mean()),
                "Mean for values from 0 to 365 days"
            ),
            (
                "AVAILABLE ALL YEAR",
                f"{int((valid == 365).sum()):,}",
                "Listings available for 365 days"
            ),
            (
                "ZERO AVAILABLE DAYS",
                f"{int((valid == 0).sum()):,}",
                "Listings with no available days"
            ),
            (
                "INVALID RANGE VALUES",
                f"{int((~availability.between(0, 365)).sum()):,}",
                "Values outside 0–365 days"
            ),
        ])


        c1, c2 = st.columns(2)

        with c1:

            if not valid.empty:

                fig = px.histogram(
                    pd.DataFrame({
                        "Available days": valid
                    }),
                    x="Available days",
                    nbins=40,
                    title="Availability distribution (valid 0–365 days)",
                    color_discrete_sequence=[THEME["accent"]]
                )

                show_chart(
                    fig,
                    390,
                    "availability_hist"
                )

            else:

                empty_message(
                    "No valid availability values from 0 to 365 days were found."
                )


        with c2:

            if room_col:

                temp = filtered[
                    [room_col, availability_col]
                ].dropna().copy()

                temp = temp[
                    temp[availability_col].between(0, 365)
                ]

                if not temp.empty:

                    avg = (
                        temp.groupby(room_col)[availability_col]
                        .mean()
                        .reset_index(name="Average available days")
                    )

                    fig = px.bar(
                        avg,
                        x=room_col,
                        y="Average available days",
                        color=room_col,
                        title="Average availability by room type"
                    )

                    show_chart(
                        fig,
                        390,
                        "availability_room"
                    )

                else:

                    empty_message(
                        "No valid availability by room type is available."
                    )


        if minimum_nights_col:

            minimums = filtered[minimum_nights_col].dropna()

            minimums = minimums[
                minimums >= 0
            ]

            if not minimums.empty:

                upper = minimums.quantile(.99)

                plot_minimums = minimums[
                    minimums <= upper
                ]

                fig = px.histogram(
                    pd.DataFrame({
                        "Minimum nights": plot_minimums
                    }),
                    x="Minimum nights",
                    nbins=40,
                    title="Minimum-night requirements (up to 99th percentile)",
                    color_discrete_sequence=[THEME["accent2"]]
                )

                show_chart(
                    fig,
                    370,
                    "minimum_nights"
                )


        instant_col = COL.get("instant_bookable")

        if instant_col:

            counts = (
                filtered[instant_col]
                .fillna("Unknown")
                .astype(str)
                .value_counts()
                .rename_axis("Instant bookable")
                .reset_index(name="Listings")
            )

            fig = px.pie(
                counts,
                names="Instant bookable",
                values="Listings",
                hole=.6,
                title="Instant booking availability",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            show_chart(
                fig,
                370,
                "instant_booking"
            )

    else:

        empty_message(
            "Availability analysis needs an availability-days column."
        )


# ============================================================
# TAB 7: DATA EXPLORER
# ============================================================

with tabs[6]:

    section_title(
        "Dataset explorer",
        "Preview the source file, search filtered records and export the results."
    )

    st.markdown("#### Original dataset preview")

    st.dataframe(
        original.head(20),
        width="stretch",
        height=330,
        hide_index=True
    )


    st.markdown("#### Search filtered records")

    search = st.text_input(
        "Search listing, neighbourhood, room type or host",
        placeholder="Type a search term...",
        key="data_search"
    )

    view = filtered.copy()

    if search.strip():

        text_cols = view.select_dtypes(
            include=["object", "string"]
        ).columns.tolist()

        if text_cols:

            mask = pd.Series(
                False,
                index=view.index
            )

            for c in text_cols:

                mask |= (
                    view[c]
                    .astype("string")
                    .str.contains(
                        re.escape(search.strip()),
                        case=False,
                        na=False
                    )
                )

            view = view[mask]


    page_size = st.selectbox(
        "Rows per page",
        [25, 50, 100, 250, 500],
        index=2,
        key="data_page_size"
    )

    total_pages = max(
        1,
        int(np.ceil(len(view) / page_size))
    )

    page_num = st.number_input(
        "Page number",
        min_value=1,
        max_value=total_pages,
        value=1,
        step=1,
        key="data_page_num"
    )

    start = (
        int(page_num) - 1
    ) * int(page_size)

    st.caption(
        f"{len(view):,} matching records · Page {int(page_num)} of {total_pages}"
    )

    st.dataframe(
        view.iloc[start:start + int(page_size)],
        width="stretch",
        height=480,
        hide_index=True
    )


    c1, c2 = st.columns(2)

    with c1:

        download_csv(
            "⬇️ Download filtered CSV",
            view,
            "airbnb_filtered_data.csv",
            "download_filtered_csv"
        )

    with c2:

        download_csv(
            "⬇️ Download cleaned dataset",
            cleaned,
            "airbnb_cleaned_dataset.csv",
            "download_cleaned_csv"
        )


# ============================================================
# TAB 8: DATA QUALITY
# ============================================================

with tabs[7]:

    section_title(
        "Data quality & preparation",
        "Review missing values, duplicates, types and unusual records in the uploaded source."
    )

    missing = (
        original.isna()
        .sum()
        .rename("Missing values")
        .reset_index()
    )

    missing.columns = [
        "Column",
        "Missing values"
    ]

    missing["Missing %"] = (
        missing["Missing values"]
        / max(len(original), 1)
        * 100
    ).round(2)

    duplicate_count = int(
        original.duplicated().sum()
    )

    missing_cells = int(
        original.isna().sum().sum()
    )

    total_cells = max(
        original.shape[0] * original.shape[1],
        1
    )

    metric_row([
        (
            "SOURCE ROWS",
            f"{len(original):,}",
            "Rows in uploaded CSV"
        ),
        (
            "SOURCE COLUMNS",
            f"{original.shape[1]:,}",
            "Columns in uploaded CSV"
        ),
        (
            "EXACT DUPLICATES",
            f"{duplicate_count:,}",
            "Exact duplicate records in source"
        ),
        (
            "MISSING CELLS",
            f"{missing_cells:,}",
            f"{missing_cells / total_cells * 100:.2f}% of all cells"
        ),
    ])


    c1, c2 = st.columns(2)

    with c1:

        top_missing = (
            missing.sort_values(
                "Missing %",
                ascending=True
            )
            .tail(18)
        )

        fig = px.bar(
            top_missing,
            x="Missing %",
            y="Column",
            orientation="h",
            title="Columns with the most missing values",
            color="Missing %",
            color_continuous_scale="Reds"
        )

        show_chart(
            fig,
            490,
            "quality_missing"
        )


    with c2:

        numeric_data = data.select_dtypes(
            include=np.number
        ).copy()

        for id_col in [
            COL.get("listing_id"),
            COL.get("host_id")
        ]:

            if id_col and id_col in numeric_data.columns:

                numeric_data = numeric_data.drop(
                    columns=[id_col]
                )


        if numeric_data.shape[1] >= 2:

            correlation = numeric_data.corr(
                numeric_only=True
            )

            fig = px.imshow(
                correlation,
                text_auto=".2f",
                aspect="auto",
                title="Correlation between numeric fields",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1
            )

            show_chart(
                fig,
                490,
                "quality_correlation"
            )

        else:

            empty_message(
                "At least two numeric measures are required for a correlation heatmap."
            )


    st.markdown("#### Missing-value report")

    st.dataframe(
        missing.sort_values(
            "Missing values",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )


    st.markdown("#### Column schema and completeness")

    schema = pd.DataFrame({

        "Column": original.columns.astype(str),

        "Original type": [
            str(original[c].dtype)
            for c in original.columns
        ],

        "Non-null values": [
            int(original[c].notna().sum())
            for c in original.columns
        ],

        "Unique values": [
            int(original[c].nunique(dropna=True))
            for c in original.columns
        ],

    })

    st.dataframe(
        schema,
        width="stretch",
        hide_index=True
    )


    st.markdown("#### Summary statistics")

    stats = (
        data.describe(include="all")
        .T
        .reset_index()
        .rename(columns={"index": "Column"})
    )

    st.dataframe(
        stats,
        width="stretch",
        hide_index=True
    )


    checks = []

    if minimum_nights_col:

        checks.append({

            "Data check": "Negative minimum-night values",

            "Records": int(
                (data[minimum_nights_col] < 0).sum()
            ),

            "Expected condition": (
                "Minimum nights should not be negative"
            )

        })


    if availability_col:

        vals = data[availability_col]

        checks.append({

            "Data check": "Availability outside 0–365",

            "Records": int(
                (
                    vals.notna()
                    & ~vals.between(0, 365)
                ).sum()
            ),

            "Expected condition": (
                "Availability should be between 0 and 365 days"
            )

        })


    if last_review_col:

        vals = data[last_review_col]

        checks.append({

            "Data check": "Last-review dates after today",

            "Records": int(
                (
                    vals > pd.Timestamp.today().normalize()
                ).sum()
            ),

            "Expected condition": (
                "Review dates should not be in the future"
            )

        })


    checks.append({

        "Data check": "Rows removed from cleaned dataset",

        "Records": int(
            len(original) - len(cleaned)
        ),

        "Expected condition": (
            "Exact duplicates excluded from cleaned export"
        )

    })


    st.markdown("#### Unusual-value checks")

    st.dataframe(
        pd.DataFrame(checks),
        width="stretch",
        hide_index=True
    )


    with st.expander(
        "View duplicate source rows (up to 250)"
    ):

        duplicates = original[
            original.duplicated(keep=False)
        ]

        st.dataframe(
            duplicates.head(250),
            width="stretch",
            height=350,
            hide_index=True
        )


    c1, c2 = st.columns(2)

    with c1:

        download_csv(
            "⬇️ Download missing-value report",
            missing,
            "airbnb_missing_values_report.csv",
            "download_missing_report"
        )

    with c2:

        download_csv(
            "⬇️ Download quality checks",
            pd.DataFrame(checks),
            "airbnb_quality_checks.csv",
            "download_quality_checks"
        )


# ============================================================
# TAB 9: INSIGHTS
# All insights are displayed as normal readable Streamlit cards.
# ============================================================

with tabs[8]:

    section_title(
        "Business insights",
        "Every insight below is calculated dynamically from the currently filtered data."
    )

    insight_count = 0


    if borough_col:

        counts = (
            filtered[borough_col]
            .dropna()
            .value_counts()
        )

        if not counts.empty:

            share = (
                counts.iloc[0]
                / max(counts.sum(), 1)
                * 100
            )

            render_insight(
                "Largest listing concentration",
                f"{counts.index[0]} has the largest number of listings: "
                f"{int(counts.iloc[0]):,} "
                f"({share:.1f}% of classified listings in the current selection)."
            )

            insight_count += 1


    if room_col:

        counts = (
            filtered[room_col]
            .dropna()
            .value_counts()
        )

        if not counts.empty:

            share = (
                counts.iloc[0]
                / max(counts.sum(), 1)
                * 100
            )

            render_insight(
                "Most common room type",
                f"{counts.index[0]} is the most common room type, "
                f"with {int(counts.iloc[0]):,} listings "
                f"({share:.1f}% of classified listings)."
            )

            insight_count += 1


    if neighbourhood_col:

        counts = (
            filtered[neighbourhood_col]
            .dropna()
            .value_counts()
        )

        if not counts.empty:

            render_insight(
                "Leading neighbourhood",
                f"{counts.index[0]} has the largest listing count "
                f"among neighbourhoods, with {int(counts.iloc[0]):,} listings."
            )

            insight_count += 1


    if price_col and filtered[price_col].notna().any():

        prices = filtered[price_col].dropna()

        q1 = prices.quantile(.25)
        q3 = prices.quantile(.75)
        iqr = q3 - q1

        outliers = int(
            (
                (prices < q1 - 1.5 * iqr)
                | (prices > q3 + 1.5 * iqr)
            ).sum()
        )

        render_insight(
            "Pricing pattern",
            f"The median nightly price is {money(prices.median())}. "
            f"The middle 50% of prices range from {money(q1)} to {money(q3)}."
        )

        render_insight(
            "Potential price outliers",
            f"The IQR rule flags {outliers:,} price values outside "
            "the usual middle range. These are flagged for review, "
            "not automatically removed."
        )

        insight_count += 2


    if borough_col and price_col:

        area = grouped_mean(
            filtered,
            borough_col,
            price_col,
            "Average price"
        )

        if len(area) >= 2:

            highest = area.iloc[0]
            lowest = area.iloc[-1]

            render_insight(
                "Area price comparison",
                f"{highest[borough_col]} has the highest average price "
                f"({money(highest['Average price'])}), while "
                f"{lowest[borough_col]} has the lowest "
                f"({money(lowest['Average price'])}) among areas with valid prices."
            )

            insight_count += 1


    if rating_col and filtered[rating_col].notna().any():

        valid_rating = filtered[rating_col].dropna()

        render_insight(
            "Guest rating",
            f"The average recorded rating is "
            f"{valid_rating.mean():.2f} out of 5, "
            f"based on {len(valid_rating):,} listings with ratings."
        )

        insight_count += 1


    if reviews_col and filtered[reviews_col].notna().any():

        top_index = filtered[reviews_col].idxmax()
        top_value = filtered.loc[top_index, reviews_col]

        if (
            COL.get("listing_name")
            and pd.notna(
                filtered.loc[top_index, COL["listing_name"]]
            )
        ):

            listing_name = str(
                filtered.loc[top_index, COL["listing_name"]]
            )

        else:

            listing_name = "Listing name not recorded"

        render_insight(
            "Most-reviewed listing",
            f"The highest review count in the current selection is "
            f"{int(top_value):,} for: {listing_name}."
        )

        insight_count += 1


    if not insight_count:

        st.info(
            "There are not enough compatible fields or valid values "
            "to generate business insights for this file."
        )


    st.markdown("### Analysis summary")

    summary = pd.DataFrame([

        {
            "Metric": "Filtered listings",
            "Value": len(filtered)
        },

        {
            "Metric": "Average nightly price",
            "Value": avg_price
        },

        {
            "Metric": "Unique hosts",
            "Value": unique_hosts
        },

        {
            "Metric": "Total reviews",
            "Value": total_reviews
        },

        {
            "Metric": "Average rating",
            "Value": avg_rating
        },

        {
            "Metric": "Source duplicate rows",
            "Value": int(original.duplicated().sum())
        },

    ])

    st.dataframe(
        summary,
        width="stretch",
        hide_index=True
    )

    download_csv(
        "⬇️ Download analysis summary",
        summary,
        "airbnb_analysis_summary.csv",
        "download_analysis_summary"
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    f"Airbnb Market Intelligence · {len(filtered):,} filtered records · "
    f"Source: {source_name} · "
    f"Updated {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)
