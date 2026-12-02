
import html
import io
import re
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# AIRBNB MARKET INTELLIGENCE DASHBOARD
# Dataset: Airbnb_Open_Data(1).csv
# ============================================================

st.set_page_config(
    page_title="Airbnb | Market Intelligence",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 1. THEMES
# ============================================================

THEMES = {
    "Midnight Dark": {
        "bg": "#0B1220",
        "panel": "#121D2E",
        "panel2": "#18263A",
        "text": "#F3F6FA",
        "muted": "#A8B5C7",
        "accent": "#36C2B4",
        "accent2": "#8CA4FF",
        "border": "#26364D",
        "plot": "plotly_dark",
        "hero_overlay": "rgba(7, 18, 31, .82)"
    },
    "Ocean Blue": {
        "bg": "#EEF4FA",
        "panel": "#FFFFFF",
        "panel2": "#F5F8FC",
        "text": "#152B43",
        "muted": "#5D7188",
        "accent": "#087EBC",
        "accent2": "#6C63D9",
        "border": "#D8E3EF",
        "plot": "plotly_white",
        "hero_overlay": "rgba(9, 36, 59, .78)"
    },
    "Pearl Light": {
        "bg": "#F4F6FA",
        "panel": "#FFFFFF",
        "panel2": "#F8FAFD",
        "text": "#172B4D",
        "muted": "#65758B",
        "accent": "#167D8D",
        "accent2": "#5276D9",
        "border": "#E2E8F0",
        "plot": "plotly_white",
        "hero_overlay": "rgba(12, 31, 52, .80)"
    },
    "Forest Green": {
        "bg": "#EFF5F0",
        "panel": "#FFFFFF",
        "panel2": "#F7FAF7",
        "text": "#173B2B",
        "muted": "#617568",
        "accent": "#247A55",
        "accent2": "#B07A3F",
        "border": "#DCE8DF",
        "plot": "plotly_white",
        "hero_overlay": "rgba(12, 42, 29, .82)"
    }
}


# ============================================================
# 2. HELPER FUNCTIONS
# ============================================================

def normalize_headers(frame):

    out = frame.copy()

    out.columns = [
        re.sub(
            r"_+",
            "_",
            re.sub(
                r"[^a-z0-9]+",
                "_",
                str(c).strip().lower()
            )
        ).strip("_")
        for c in out.columns
    ]

    return out


def parse_number(series):

    cleaned = series.astype("string").str.strip()

    cleaned = cleaned.str.replace(
        r"[$,£€₹\s]",
        "",
        regex=True
    )

    cleaned = cleaned.str.replace(
        r"[^0-9.\-]",
        "",
        regex=True
    )

    return pd.to_numeric(
        cleaned,
        errors="coerce"
    )


def first_existing(frame, names):

    for name in names:

        if name in frame.columns:
            return name

    return None


@st.cache_data(show_spinner=False, max_entries=3)
def read_csv_cached(file_bytes):

    try:

        return pd.read_csv(
            io.BytesIO(file_bytes),
            low_memory=False,
            encoding="utf-8-sig"
        )

    except UnicodeDecodeError:

        return pd.read_csv(
            io.BytesIO(file_bytes),
            low_memory=False,
            encoding="latin-1"
        )


def style_chart(fig, theme, height=390):

    fig.update_layout(
        template=theme["plot"],
        height=height,
        margin=dict(
            l=18,
            r=18,
            t=58,
            b=20
        ),
        font=dict(
            family="Inter, Arial, sans-serif",
            color=theme["text"],
            size=12
        ),
        title=dict(
            font=dict(
                size=17,
                color=theme["text"]
            ),
            x=0.02,
            xanchor="left"
        ),
        paper_bgcolor=theme["panel"],
        plot_bgcolor=theme["panel"],
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        hoverlabel=dict(
            bgcolor=theme["panel2"],
            font_color=theme["text"]
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=theme["border"]
    )

    fig.update_yaxes(
        showgrid=True,
        gridcolor=theme["border"],
        zeroline=False
    )

    return fig


def show_chart(fig, theme, height=390, key=None):

    style_chart(fig, theme, height)

    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={
            "displaylogo": False,
            "responsive": True
        },
        key=key
    )


def money(value):

    if pd.isna(value):
        return "—"

    return f"${value:,.0f}"


def number(value, decimals=0):

    if pd.isna(value):
        return "—"

    return f"{value:,.{decimals}f}"


def metric_cards(items):

    cols = st.columns(len(items))

    for col, (label, value, hint) in zip(cols, items):

        with col:

            st.metric(
                label=label,
                value=value,
                help=hint
            )


def title_block(
    title,
    subtitle="",
    eyebrow="AIRBNB MARKET INTELLIGENCE"
):

    st.markdown(
        f'<div class="section-eyebrow">{eyebrow}</div>'
        f'<h2 class="section-title">{title}</h2>'
        + (
            f'<p class="section-subtitle">{subtitle}</p>'
            if subtitle else ""
        ),
        unsafe_allow_html=True
    )


def empty_chart_message(message):

    st.info(message)


def download_csv_button(
    label,
    frame,
    filename,
    key
):

    csv_bytes = frame.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        label=label,
        data=csv_bytes,
        file_name=filename,
        mime="text/csv",
        width="stretch",
        key=key
    )


def safe_group_mean(
    frame,
    group_col,
    value_col,
    output_name="Average"
):

    if (
        group_col not in frame.columns
        or value_col not in frame.columns
    ):

        return pd.DataFrame()

    result = (
        frame.dropna(
            subset=[group_col, value_col]
        )
        .groupby(
            group_col,
            dropna=False
        )[value_col]
        .mean()
        .sort_values(ascending=False)
        .rename(output_name)
        .reset_index()
    )

    return result


# ============================================================
# 3. COLUMN RECOGNITION
# ============================================================

ALIASES = {

    "listing_id": [
        "id",
        "listing_id"
    ],

    "listing_name": [
        "name",
        "listing_name"
    ],

    "host_id": [
        "host_id"
    ],

    "host_name": [
        "host_name"
    ],

    "host_verified": [
        "host_identity_verified",
        "host_verified"
    ],

    "borough": [
        "neighbourhood_group",
        "neighborhood_group",
        "borough"
    ],

    "neighbourhood": [
        "neighbourhood",
        "neighborhood",
        "area"
    ],

    "latitude": [
        "lat",
        "latitude"
    ],

    "longitude": [
        "long",
        "longitude",
        "lng"
    ],

    "country": [
        "country"
    ],

    "country_code": [
        "country_code",
        "countrycode"
    ],

    "instant_bookable": [
        "instant_bookable"
    ],

    "cancellation_policy": [
        "cancellation_policy"
    ],

    "room_type": [
        "room_type",
        "property_type"
    ],

    "construction_year": [
        "construction_year",
        "year_built"
    ],

    "price": [
        "price",
        "nightly_price"
    ],

    "service_fee": [
        "service_fee"
    ],

    "minimum_nights": [
        "minimum_nights",
        "min_nights"
    ],

    "number_of_reviews": [
        "number_of_reviews",
        "reviews_count"
    ],

    "last_review": [
        "last_review",
        "review_date"
    ],

    "reviews_per_month": [
        "reviews_per_month"
    ],

    "rating": [
        "review_rate_number",
        "review_rating",
        "rating"
    ],

    "host_listing_count": [
        "calculated_host_listings_count",
        "host_listings_count"
    ],

    "availability": [
        "availability_365",
        "availability_days",
        "availability"
    ],

    "house_rules": [
        "house_rules"
    ],

    "license": [
        "license"
    ]
}


# ============================================================
# 4. SIDEBAR: UPLOAD, THEME AND FILTERS
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class='brand-mark'>
            🏡 <span>AIRBNB</span><small>INSIGHTS</small>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption("MARKET INTELLIGENCE WORKSPACE")

    st.markdown("### 📂 Dataset upload")

    uploaded_file = st.file_uploader(
        "Choose your Airbnb CSV file",
        type=["csv"],
        key="airbnb_csv_upload",
        help="Upload Airbnb_Open_Data(1).csv or another Airbnb CSV with compatible columns.",
        width="stretch"
    )

    if uploaded_file is not None:

        st.success(
            f"Loaded: {uploaded_file.name}"
        )

        st.caption(
            f"File size: {uploaded_file.size / (1024 * 1024):.1f} MB"
        )

    st.markdown("---")

    theme_name = st.selectbox(
        "🎨 Dashboard appearance",
        list(THEMES.keys()),
        index=0,
        key="dashboard_theme"
    )

    st.markdown("---")

    st.markdown("### 🎛️ Filters")

    st.caption(
        "All KPI cards, charts, insights and tables respond to these filters."
    )

    reset = st.button(
        "↺ Reset all filters",
        width="stretch",
        key="reset_filters"
    )

    if reset:

        for state_key in [
            "filter_borough",
            "filter_room",
            "filter_neighbourhood",
            "filter_verified",
            "filter_price",
            "filter_dates",
            "filter_cancel"
        ]:

            st.session_state.pop(
                state_key,
                None
            )

        st.rerun()


T = THEMES[theme_name]


# ============================================================
# 5. PROFESSIONAL CSS
# ============================================================

st.markdown(
f"""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap'
);

:root {{
    color-scheme: {'dark' if theme_name == 'Midnight Dark' else 'light'};
}}

.stApp {{
    background: {T['bg']};
    color: {T['text']};
    font-family: 'DM Sans', Arial, sans-serif;
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stSidebar"] {{
    background: {T['panel']};
    border-right: 1px solid {T['border']};
}}

[data-testid="stSidebar"] * {{
    color: {T['text']};
}}

.block-container {{
    max-width: 1600px;
    padding-top: 1.1rem;
    padding-bottom: 3rem;
}}

h1, h2, h3, h4 {{
    color: {T['text']} !important;
    font-family: 'Manrope', Arial, sans-serif;
}}

p, label, .stCaption {{
    color: {T['muted']};
}}

.brand-mark {{
    display: flex;
    align-items: center;
    gap: 8px;
    color: {T['text']};
    font-size: 1.18rem;
    font-weight: 800;
    letter-spacing: .06em;
}}

.brand-mark span {{
    color: {T['text']};
}}

.brand-mark small {{
    color: {T['accent']};
    font-size: .67rem;
    letter-spacing: .17em;
    margin-left: 2px;
}}

.hero {{
    padding: 34px 36px;
    border-radius: 22px;
    margin: 2px 0 24px 0;
    border: 1px solid {T['border']};
    background:
        linear-gradient(
            100deg,
            {T['hero_overlay']},
            {T['hero_overlay']}
        ),
        url(
        'https://images.unsplash.com/photo-1511818966892-d7d671e672a2?auto=format&fit=crop&w=1800&q=85'
        ) center/cover;
    box-shadow: 0 18px 50px rgba(0,0,0,.13);
}}

.hero-kicker {{
    color: {T['accent']};
    font-size: .72rem;
    letter-spacing: .19em;
    font-weight: 800;
}}

.hero h1 {{
    color: #FFFFFF !important;
    font-size: clamp(1.9rem, 3vw, 2.8rem);
    line-height: 1.15;
    margin: .55rem 0 .6rem 0;
}}

.hero p {{
    color: #E5EDF5 !important;
    font-size: 1rem;
    max-width: 850px;
    margin-bottom: 0;
}}

.hero-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 18px;
}}

.hero-pill {{
    border: 1px solid rgba(255,255,255,.28);
    background: rgba(255,255,255,.09);
    color: #F7FAFC;
    padding: 6px 10px;
    border-radius: 999px;
    font-size: .75rem;
}}

.section-eyebrow {{
    color: {T['accent']};
    font-size: .69rem;
    letter-spacing: .16em;
    font-weight: 800;
    margin-top: 10px;
}}

.section-title {{
    font-size: 1.45rem;
    margin: .15rem 0 .18rem 0;
}}

.section-subtitle {{
    color: {T['muted']};
    margin: 0 0 16px 0;
    font-size: .9rem;
}}

div[data-testid="stMetric"] {{
    background: {T['panel']};
    border: 1px solid {T['border']};
    border-radius: 16px;
    padding: 16px 17px;
    box-shadow: 0 7px 22px rgba(0,0,0,.06);
    min-height: 112px;
}}

div[data-testid="stMetricLabel"] p {{
    color: {T['muted']} !important;
    font-size: .74rem;
    font-weight: 700;
    letter-spacing: .04em;
}}

div[data-testid="stMetricValue"] {{
    color: {T['text']} !important;
    font-family: 'Manrope', Arial, sans-serif;
}}

div[data-testid="stPlotlyChart"] {{
    background: {T['panel']};
    border: 1px solid {T['border']};
    border-radius: 16px;
    padding: 7px;
}}

div[data-testid="stDataFrame"] {{
    border: 1px solid {T['border']};
    border-radius: 13px;
    overflow: hidden;
}}

/* Horizontal navigation */

div[role="radiogroup"] {{
    display: flex;
    flex-wrap: nowrap;
    overflow-x: auto;
    gap: 7px;
    padding: 10px;
    background: {T['panel']};
    border: 1px solid {T['border']};
    border-radius: 15px;
    margin: 8px 0 20px 0;
}}

div[role="radiogroup"] label {{
    flex: 0 0 auto;
    white-space: nowrap;
    border: 1px solid {T['border']};
    border-radius: 10px;
    padding: 7px 12px;
    background: {T['panel2']};
}}

div[role="radiogroup"] label:has(input:checked) {{
    background: {T['accent']};
    border-color: {T['accent']};
}}

div[role="radiogroup"] label:has(input:checked) p {{
    color: #071B25 !important;
    font-weight: 800;
}}

.stButton button,
.stDownloadButton button {{
    border-radius: 10px;
    font-weight: 700;
}}

hr {{
    border-color: {T['border']};
}}

.small-note {{
    color: {T['muted']};
    font-size: .78rem;
}}

.insight-card {{
    background: {T['panel']};
    border: 1px solid {T['border']};
    border-left: 4px solid {T['accent']};
    border-radius: 13px;
    padding: 14px 16px;
    margin: 7px 0;
}}

.insight-title {{
    color: {T['text']};
    font-weight: 800;
    margin-bottom: 4px;
}}

.insight-text {{
    color: {T['muted']};
    font-size: .88rem;
}}

@media (max-width: 760px) {{
    .hero {{
        padding: 24px 20px;
    }}

    .block-container {{
        padding-left: 1rem;
        padding-right: 1rem;
    }}
}}

</style>
""",
unsafe_allow_html=True
)


# ============================================================
# 6. LOAD DATASET
# ============================================================

if uploaded_file is not None:

    try:

        raw_df = read_csv_cached(
            uploaded_file.getvalue()
        )

        source_name = uploaded_file.name

    except Exception as exc:

        st.error(
            f"The CSV could not be read. Please check that it is a valid CSV file. Details: {exc}"
        )

        st.stop()

else:

    st.markdown(
        """
        <div class="hero">
            <div class="hero-kicker">
                AIRBNB MARKET INTELLIGENCE
            </div>

            <h1>
                Understand your short-stay market.
            </h1>

            <p>
                Upload an Airbnb CSV to explore neighbourhood demand,
                nightly pricing, host performance, guest reviews
                and availability in one workspace.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.info(
        "Your upload area is in the left sidebar under **Dataset upload**. Upload Airbnb_Open_Data(1).csv to begin."
    )

    st.stop()


if raw_df.empty or len(raw_df.columns) == 0:

    st.error(
        "The uploaded CSV is empty or has no readable columns. Please upload a valid Airbnb CSV."
    )

    st.stop()


# ============================================================
# 7. DATA CLEANING AND COLUMN MAPPING
# ============================================================

original_df = raw_df.copy()

data = normalize_headers(raw_df)

C = {
    role: first_existing(data, candidates)
    for role, candidates in ALIASES.items()
}


NUMERIC_ROLES = [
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
    "availability"
]


for role in NUMERIC_ROLES:

    column = C.get(role)

    if column and column in data.columns:

        data[column] = parse_number(
            data[column]
        )


if C.get("last_review"):

    data[C["last_review"]] = pd.to_datetime(
        data[C["last_review"]],
        errors="coerce"
    )


# Clean whitespace without changing the original source data.

for column in data.select_dtypes(
    include=["object", "string"]
).columns:

    data[column] = (
        data[column]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )


# Correct known spelling variations.

if C.get("borough"):

    borough_col = C["borough"]

    data[borough_col] = data[borough_col].replace({
        "manhatan": "Manhattan",
        "Manhatan": "Manhattan",
        "brookln": "Brooklyn",
        "Brookln": "Brooklyn"
    })


# Cleaned export removes exact duplicate rows.
# The original dataset remains unchanged for the quality report.

cleaned_df = data.loc[
    ~original_df.duplicated(keep="first")
].copy()


# Fill selected missing categorical values only.

for role, label in {

    "listing_name": "Unknown Listing",
    "host_name": "Unknown Host",
    "host_verified": "Unknown",
    "borough": "Unknown",
    "neighbourhood": "Unknown",
    "room_type": "Unknown",
    "instant_bookable": "Unknown",
    "cancellation_policy": "Unknown"

}.items():

    column = C.get(role)

    if column and column in cleaned_df.columns:

        cleaned_df[column] = cleaned_df[column].fillna(
            label
        )


# Numerical missing values are deliberately not imputed.

analysis_df = cleaned_df.copy()


# ============================================================
# 8. SIDEBAR FILTERS
# ============================================================

with st.sidebar:

    borough_col = C.get("borough")

    if borough_col:

        options = sorted(
            cleaned_df[borough_col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        chosen = st.multiselect(
            "Neighbourhood group",
            options,
            default=options,
            key="filter_borough"
        )

        analysis_df = analysis_df[
            analysis_df[borough_col].astype(str).isin(chosen)
        ]


    room_col = C.get("room_type")

    if room_col:

        options = sorted(
            cleaned_df[room_col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        chosen = st.multiselect(
            "Room type",
            options,
            default=options,
            key="filter_room"
        )

        analysis_df = analysis_df[
            analysis_df[room_col].astype(str).isin(chosen)
        ]


    neighbourhood_col = C.get("neighbourhood")

    if neighbourhood_col:

        options = sorted(
            cleaned_df[neighbourhood_col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        chosen = st.multiselect(
            "Neighbourhood (optional)",
            options,
            default=[],
            key="filter_neighbourhood"
        )

        if chosen:

            analysis_df = analysis_df[
                analysis_df[neighbourhood_col].astype(str).isin(chosen)
            ]


    verified_col = C.get("host_verified")

    if verified_col:

        options = sorted(
            cleaned_df[verified_col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        chosen = st.multiselect(
            "Host verification",
            options,
            default=options,
            key="filter_verified"
        )

        analysis_df = analysis_df[
            analysis_df[verified_col].astype(str).isin(chosen)
        ]


    cancel_col = C.get("cancellation_policy")

    if cancel_col:

        options = sorted(
            cleaned_df[cancel_col]
            .dropna()
            .astype(str)
            .unique()
            .tolist()
        )

        chosen = st.multiselect(
            "Cancellation policy",
            options,
            default=options,
            key="filter_cancel"
        )

        analysis_df = analysis_df[
            analysis_df[cancel_col].astype(str).isin(chosen)
        ]


    price_col = C.get("price")

    price_values = (
        cleaned_df[price_col].dropna()
        if price_col
        else pd.Series(dtype=float)
    )

    if not price_values.empty:

        price_min = float(price_values.min())
        price_max = float(price_values.max())

        if price_min < price_max:

            step = (
                1.0
                if price_max <= 5000
                else max(
                    1.0,
                    round((price_max - price_min) / 500, 0)
                )
            )

            price_range = st.slider(
                "Nightly price range ($)",
                min_value=float(price_min),
                max_value=float(price_max),
                value=(float(price_min), float(price_max)),
                step=float(step),
                key="filter_price"
            )

            analysis_df = analysis_df[
                analysis_df[price_col].isna()
                | analysis_df[price_col].between(
                    price_range[0],
                    price_range[1]
                )
            ]


    date_col = C.get("last_review")

    if date_col:

        date_values = cleaned_df[date_col].dropna()

        if len(date_values) > 1:

            min_date = date_values.min().date()
            max_date = date_values.max().date()

            selected_dates = st.date_input(
                "Last review date range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="filter_dates"
            )

            if (
                isinstance(selected_dates, (tuple, list))
                and len(selected_dates) == 2
            ):

                start_date, end_date = selected_dates

                analysis_df = analysis_df[
                    analysis_df[date_col].isna()
                    | analysis_df[date_col].dt.date.between(
                        start_date,
                        end_date
                    )
                ]


    st.caption(
        f"Filtered records: **{len(analysis_df):,}** / **{len(cleaned_df):,}**"
    )


filtered = analysis_df.copy()


if filtered.empty:

    st.warning(
        "No records match the selected filters. Use Reset all filters in the sidebar."
    )

    st.stop()


# ============================================================
# 9. COMMON COLUMN REFERENCES AND KPIs
# ============================================================

def col(role):
    return C.get(role)


price_col = col("price")
room_col = col("room_type")
borough_col = col("borough")
neighbourhood_col = col("neighbourhood")
host_id_col = col("host_id")
host_name_col = col("host_name")
reviews_col = col("number_of_reviews")
rating_col = col("rating")
last_review_col = col("last_review")
availability_col = col("availability")
minimum_nights_col = col("minimum_nights")
lat_col = col("latitude")
lon_col = col("longitude")


avg_price = (
    filtered[price_col].mean()
    if price_col
    else np.nan
)

unique_hosts = (
    filtered[host_id_col].nunique()
    if host_id_col
    else np.nan
)

total_reviews = (
    filtered[reviews_col].sum(min_count=1)
    if reviews_col
    else np.nan
)

avg_rating = (
    filtered[rating_col].mean()
    if rating_col
    else np.nan
)


# ============================================================
# 10. DASHBOARD HEADER
# ============================================================

st.markdown(
    f"""
    <div class="hero">

        <div class="hero-kicker">
            AIRBNB MARKET INTELLIGENCE • {datetime.now().strftime('%d %b %Y')}
        </div>

        <h1>
            Airbnb Market Intelligence
        </h1>

        <p>
            Explore listing distribution, pricing performance,
            host activity and guest engagement with one
            connected analytics workspace.
        </p>

        <div class="hero-pills">

            <span class="hero-pill">
                📁 {html.escape(source_name)}
            </span>

            <span class="hero-pill">
                🏠 {len(filtered):,} filtered listings
            </span>

            <span class="hero-pill">
                🎨 {theme_name}
            </span>

        </div>

    </div>
    """,
    unsafe_allow_html=True
)


# ============================================================
# 11. HORIZONTAL NAVIGATION
# ============================================================

PAGES = [
    "📊 Overview",
    "🗺️ Location",
    "💰 Pricing",
    "🧑‍💼 Hosts",
    "⭐ Reviews",
    "📅 Availability",
    "🔎 Data Explorer",
    "🧹 Data Quality",
    "💡 Insights"
]


page = st.radio(
    "Dashboard navigation",
    PAGES,
    horizontal=True,
    label_visibility="collapsed",
    key="dashboard_page"
)


# ============================================================
# PAGE 1: OVERVIEW
# ============================================================

if page == "📊 Overview":

    title_block(
        "Executive overview",
        "A high-level snapshot of the selected Airbnb market and listing mix."
    )

    metric_cards([

        (
            "TOTAL LISTINGS",
            f"{len(filtered):,}",
            "Rows after removing exact duplicate records and applying filters"
        ),

        (
            "AVERAGE NIGHTLY PRICE",
            money(avg_price),
            "Mean of valid numeric nightly prices; missing values are not imputed"
        ),

        (
            "UNIQUE HOSTS",
            number(unique_hosts),
            "Distinct host IDs in the filtered data"
        ),

        (
            "TOTAL REVIEWS",
            number(total_reviews),
            "Sum of listing review counts"
        ),

        (
            "AVERAGE RATING",
            f"{avg_rating:.2f} / 5"
            if pd.notna(avg_rating)
            else "—",
            "Mean rating where a rating column is available"
        )

    ])


    st.markdown("---")

    c1, c2 = st.columns(2)

    with c1:

        if room_col:

            room_counts = (
                filtered[room_col]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Room type")
                .reset_index(name="Listings")
            )

            fig = px.pie(
                room_counts,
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
                T,
                390,
                "overview_room_mix"
            )

        else:

            empty_chart_message(
                "Room type chart is unavailable because no compatible room-type column was found."
            )


    with c2:

        if borough_col:

            borough_counts = (
                filtered[borough_col]
                .fillna("Unknown")
                .value_counts()
                .sort_values()
                .reset_index()
            )

            borough_counts.columns = [
                "Neighbourhood group",
                "Listings"
            ]

            fig = px.bar(
                borough_counts,
                x="Listings",
                y="Neighbourhood group",
                orientation="h",
                title="Listings by neighbourhood group",
                color="Listings",
                color_continuous_scale="Tealgrn",
                text="Listings"
            )

            fig.update_traces(
                texttemplate="%{text:,}",
                textposition="outside",
                cliponaxis=False
            )

            show_chart(
                fig,
                T,
                390,
                "overview_borough"
            )

        else:

            empty_chart_message(
                "Neighbourhood group chart is unavailable for this file."
            )


    c3, c4 = st.columns(2)

    with c3:

        if (
            price_col
            and filtered[price_col].notna().any()
        ):

            price_chart_df = filtered.dropna(
                subset=[price_col]
            )

            fig = px.histogram(
                price_chart_df,
                x=price_col,
                nbins=45,
                marginal="box",
                title="Nightly price distribution",
                color_discrete_sequence=[T["accent"]]
            )

            fig.update_xaxes(
                title="Nightly price (USD)"
            )

            fig.update_yaxes(
                title="Number of listings"
            )

            show_chart(
                fig,
                T,
                380,
                "overview_price_hist"
            )

        else:

            empty_chart_message(
                "Price distribution is unavailable because no valid price values were found."
            )


    with c4:

        if (
            reviews_col
            and filtered[reviews_col].notna().any()
        ):

            fig = px.histogram(
                filtered.dropna(subset=[reviews_col]),
                x=reviews_col,
                nbins=40,
                title="Review-count distribution",
                color_discrete_sequence=[T["accent2"]]
            )

            fig.update_xaxes(
                title="Number of reviews"
            )

            fig.update_yaxes(
                title="Number of listings"
            )

            show_chart(
                fig,
                T,
                380,
                "overview_reviews_hist"
            )

        else:

            empty_chart_message(
                "Review distribution is unavailable for this file."
            )


# ============================================================
# PAGE 2: LOCATION
# ============================================================

elif page == "🗺️ Location":

    title_block(
        "Location intelligence",
        "Explore where listings are concentrated and compare neighbourhood performance."
    )

    if lat_col and lon_col:

        map_df = filtered.dropna(
            subset=[lat_col, lon_col]
        ).copy()

        map_df = map_df[
            map_df[lat_col].between(-90, 90)
            & map_df[lon_col].between(-180, 180)
        ]

        if not map_df.empty:

            if len(map_df) > 12000:

                map_df = map_df.sample(
                    12000,
                    random_state=42
                )

            hover_fields = [
                c for c in [
                    col("listing_name"),
                    room_col,
                    borough_col,
                    neighbourhood_col,
                    price_col,
                    reviews_col
                ]
                if c and c in map_df.columns
            ]

            color_by = (
                room_col
                if room_col
                else borough_col
            )

            fig = px.scatter_map(
                map_df,
                lat=lat_col,
                lon=lon_col,
                color=color_by if color_by else None,
                hover_name=(
                    col("listing_name")
                    if col("listing_name")
                    else None
                ),
                hover_data=hover_fields,
                zoom=9,
                map_style="carto-positron",
                title="Airbnb listing map",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            fig.update_layout(
                height=610,
                margin=dict(
                    l=5,
                    r=5,
                    t=55,
                    b=5
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                theme=None,
                config={
                    "displaylogo": False,
                    "scrollZoom": True
                },
                key="airbnb_listing_map"
            )

            st.caption(
                f"Map displays {len(map_df):,} valid coordinates (up to 12,000 points for browser performance)."
            )

        else:

            empty_chart_message(
                "No valid latitude/longitude pairs are available after filtering."
            )

    else:

        empty_chart_message(
            "The map needs latitude and longitude columns. No compatible coordinates were detected."
        )


    st.markdown("---")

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
                title="Top neighbourhood groups by listings",
                color="Listings",
                color_continuous_scale="Tealgrn"
            )

            show_chart(
                fig,
                T,
                430,
                "location_borough_counts"
            )

        else:

            empty_chart_message(
                "Neighbourhood group is not available in this dataset."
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
                T,
                430,
                "location_neighbourhoods"
            )

        else:

            empty_chart_message(
                "Neighbourhood values are not available in this dataset."
            )


    if borough_col and price_col:

        area_price = safe_group_mean(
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
                T,
                390,
                "location_area_price"
            )


# ============================================================
# PAGE 3: PRICING
# ============================================================

elif page == "💰 Pricing":

    title_block(
        "Pricing intelligence",
        "Understand nightly price levels, variation and differences by location and room type."
    )

    price_data = (
        filtered.dropna(subset=[price_col])
        if price_col
        else pd.DataFrame()
    )

    if not price_data.empty:

        q1 = price_data[price_col].quantile(0.25)
        median_price = price_data[price_col].median()
        q3 = price_data[price_col].quantile(0.75)

        metric_cards([

            (
                "AVERAGE PRICE",
                money(price_data[price_col].mean()),
                "Mean nightly price"
            ),

            (
                "MEDIAN PRICE",
                money(median_price),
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
                "MIDDLE 50% RANGE",
                f"{money(q1)} – {money(q3)}",
                "25th to 75th percentile"
            )

        ])


        c1, c2 = st.columns(2)

        with c1:

            fig = px.histogram(
                price_data,
                x=price_col,
                nbins=50,
                marginal="box",
                title="Nightly price distribution",
                color_discrete_sequence=[T["accent"]]
            )

            fig.update_xaxes(
                title="Nightly price (USD)"
            )

            show_chart(
                fig,
                T,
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

                fig.update_yaxes(
                    title="Nightly price (USD)"
                )

                show_chart(
                    fig,
                    T,
                    410,
                    "pricing_room_box"
                )

            else:

                empty_chart_message(
                    "Room-type pricing comparison is unavailable."
                )


        if borough_col:

            area_price = safe_group_mean(
                price_data,
                borough_col,
                price_col,
                "Average price"
            )

            fig = px.bar(
                area_price.sort_values("Average price"),
                x=borough_col,
                y="Average price",
                title="Average nightly price by neighbourhood group",
                color="Average price",
                color_continuous_scale="Blues"
            )

            show_chart(
                fig,
                T,
                390,
                "pricing_area_bar"
            )


        if room_col:

            room_price = safe_group_mean(
                price_data,
                room_col,
                price_col,
                "Average price"
            )

            fig = px.bar(
                room_price,
                x=room_col,
                y="Average price",
                title="Average price by room type",
                color=room_col,
                text_auto=".0f"
            )

            show_chart(
                fig,
                T,
                370,
                "pricing_room_bar"
            )


        if C.get("service_fee"):

            fee_col = C["service_fee"]

            scatter_df = filtered[
                [price_col, fee_col]
                + ([room_col] if room_col else [])
            ].dropna().copy()

            if not scatter_df.empty:

                if len(scatter_df) > 6000:

                    scatter_df = scatter_df.sample(
                        6000,
                        random_state=42
                    )

                fig = px.scatter(
                    scatter_df,
                    x=price_col,
                    y=fee_col,
                    color=room_col if room_col else None,
                    opacity=0.55,
                    render_mode="webgl",
                    title="Nightly price vs service fee",
                    labels={
                        price_col: "Nightly price (USD)",
                        fee_col: "Service fee (USD)"
                    }
                )

                show_chart(
                    fig,
                    T,
                    390,
                    "pricing_fee_scatter"
                )


        if borough_col:

            st.markdown(
                "#### Neighbourhood pricing summary"
            )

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
            )

            st.dataframe(
                summary.sort_values(
                    "Average",
                    ascending=False
                ).round(2),
                width="stretch",
                hide_index=True
            )

    else:

        empty_chart_message(
            "A numeric price column was not found or no valid price values remain after filtering."
        )


# ============================================================
# PAGE 4: HOST ANALYTICS
# ============================================================

elif page == "🧑‍💼 Hosts":

    title_block(
        "Host performance",
        "Review host portfolio size, verification status and listing-level performance."
    )

    if host_id_col:

        agg = {
            "Listings": (host_id_col, "size")
        }

        if price_col:
            agg["Average price"] = (
                price_col,
                "mean"
            )

        if reviews_col:
            agg["Total reviews"] = (
                reviews_col,
                "sum"
            )

        if rating_col:
            agg["Average rating"] = (
                rating_col,
                "mean"
            )

        host_table = (
            filtered.groupby(
                host_id_col,
                dropna=False
            )
            .agg(**agg)
            .reset_index()
        )

        host_table = host_table.sort_values(
            "Listings",
            ascending=False
        )

        metric_cards([

            (
                "UNIQUE HOSTS",
                f"{filtered[host_id_col].nunique():,}",
                "Distinct host identifiers"
            ),

            (
                "MULTI-LISTING HOSTS",
                f"{(host_table['Listings'] > 1).sum():,}",
                "Hosts with more than one listing in the filtered data"
            ),

            (
                "LARGEST PORTFOLIO",
                f"{int(host_table['Listings'].max()):,}"
                if not host_table.empty else "—",
                "Most listings associated with one host ID"
            )

        ])


        top_hosts = host_table.head(15).copy()

        if host_name_col:

            names = (
                filtered.groupby(host_id_col)[host_name_col]
                .agg(
                    lambda x:
                    x.dropna().astype(str).iloc[0]
                    if x.notna().any()
                    else "Unknown"
                )
                .reset_index()
            )

            top_hosts = top_hosts.merge(
                names,
                on=host_id_col,
                how="left"
            )

            host_label = (
                top_hosts[host_name_col]
                .fillna("Unknown")
                .astype(str)
                + " · "
                + top_hosts[host_id_col].astype(str)
            )

        else:

            host_label = top_hosts[host_id_col].astype(str)


        fig = px.bar(
            top_hosts.assign(Host=host_label),
            x="Listings",
            y="Host",
            orientation="h",
            title="Top 15 hosts by number of listings",
            color="Listings",
            color_continuous_scale="Tealgrn"
        )

        fig.update_layout(
            yaxis={
                "categoryorder": "total ascending"
            }
        )

        show_chart(
            fig,
            T,
            500,
            "host_top_listings"
        )


        if "Average price" in host_table.columns:

            multi = (
                host_table[
                    host_table["Listings"] >= 2
                ]
                .sort_values(
                    "Average price",
                    ascending=False
                )
                .head(15)
            )

            if not multi.empty:

                fig = px.bar(
                    multi,
                    x="Average price",
                    y=host_id_col,
                    orientation="h",
                    title="Highest average prices among multi-listing hosts",
                    color="Average price",
                    color_continuous_scale="Sunset"
                )

                show_chart(
                    fig,
                    T,
                    430,
                    "host_average_price"
                )


        st.markdown(
            "#### Host portfolio table"
        )

        st.dataframe(
            host_table.head(100).round(2),
            width="stretch",
            hide_index=True
        )

    else:

        empty_chart_message(
            "Host analytics require a host ID column."
        )


    if C.get("host_verified"):

        verified_col = C["host_verified"]

        c1, c2 = st.columns(2)

        with c1:

            verify_counts = (
                filtered[verified_col]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Verification")
                .reset_index(name="Listings")
            )

            fig = px.pie(
                verify_counts,
                names="Verification",
                values="Listings",
                hole=0.6,
                title="Host verification mix",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            show_chart(
                fig,
                T,
                360,
                "host_verification_pie"
            )


        with c2:

            if price_col:

                verify_price = safe_group_mean(
                    filtered,
                    verified_col,
                    price_col,
                    "Average price"
                )

                if not verify_price.empty:

                    fig = px.bar(
                        verify_price,
                        x=verified_col,
                        y="Average price",
                        color=verified_col,
                        title="Average nightly price by verification status"
                    )

                    show_chart(
                        fig,
                        T,
                        360,
                        "host_verified_price"
                    )


# ============================================================
# PAGE 5: REVIEWS AND RATINGS
# ============================================================

elif page == "⭐ Reviews":

    title_block(
        "Guest reviews & ratings",
        "Analyse review volume, rating distribution and review activity over time."
    )

    if reviews_col:

        total = filtered[reviews_col].sum(
            min_count=1
        )

        mean_reviews = filtered[reviews_col].mean()

        reviewed = int(
            (filtered[reviews_col] > 0).sum()
        )

        metric_items = [

            (
                "TOTAL REVIEWS",
                number(total),
                "Sum of reviews across filtered listings"
            ),

            (
                "AVG. REVIEWS / LISTING",
                number(mean_reviews, 1),
                "Mean listing review count"
            ),

            (
                "LISTINGS WITH REVIEWS",
                f"{reviewed:,}",
                "Listings with at least one review"
            )

        ]

        if rating_col:

            metric_items.append((
                "AVERAGE RATING",
                f"{filtered[rating_col].mean():.2f} / 5"
                if filtered[rating_col].notna().any()
                else "—",
                "Mean review rating"
            ))

        metric_cards(metric_items)


        c1, c2 = st.columns(2)

        with c1:

            fig = px.histogram(
                filtered.dropna(subset=[reviews_col]),
                x=reviews_col,
                nbins=45,
                title="Number of reviews per listing",
                color_discrete_sequence=[T["accent"]]
            )

            show_chart(
                fig,
                T,
                390,
                "reviews_hist"
            )


        with c2:

            if rating_col:

                rating_counts = (
                    filtered[rating_col]
                    .dropna()
                    .value_counts()
                    .sort_index()
                    .rename_axis("Rating")
                    .reset_index(name="Listings")
                )

                fig = px.bar(
                    rating_counts,
                    x="Rating",
                    y="Listings",
                    title="Rating distribution",
                    color="Rating",
                    color_continuous_scale="Tealgrn"
                )

                show_chart(
                    fig,
                    T,
                    390,
                    "reviews_rating"
                )

            else:

                empty_chart_message(
                    "No rating column was found in this dataset."
                )


        if room_col:

            room_review = safe_group_mean(
                filtered,
                room_col,
                reviews_col,
                "Average reviews"
            )

            if not room_review.empty:

                fig = px.bar(
                    room_review,
                    x=room_col,
                    y="Average reviews",
                    title="Average reviews by room type",
                    color=room_col
                )

                show_chart(
                    fig,
                    T,
                    380,
                    "reviews_room_type"
                )


        if C.get("reviews_per_month"):

            rpm_col = C["reviews_per_month"]

            rpm_df = filtered.dropna(
                subset=[rpm_col]
            )

            if not rpm_df.empty:

                fig = px.histogram(
                    rpm_df,
                    x=rpm_col,
                    nbins=40,
                    title="Reviews per month distribution",
                    color_discrete_sequence=[T["accent2"]]
                )

                show_chart(
                    fig,
                    T,
                    370,
                    "reviews_per_month"
                )


        if last_review_col:

            trend_df = filtered.dropna(
                subset=[last_review_col]
            ).copy()

            if not trend_df.empty:

                trend_df["Review month"] = (
                    trend_df[last_review_col]
                    .dt.to_period("M")
                    .dt.to_timestamp()
                )

                trend = (
                    trend_df.groupby("Review month")
                    .size()
                    .reset_index(name="Listings reviewed")
                )

                trend = trend.sort_values(
                    "Review month"
                )

                fig = px.line(
                    trend,
                    x="Review month",
                    y="Listings reviewed",
                    markers=True,
                    title="Listings by last-review month",
                    color_discrete_sequence=[T["accent"]]
                )

                show_chart(
                    fig,
                    T,
                    400,
                    "reviews_timeline"
                )

    else:

        empty_chart_message(
            "Review charts require a number-of-reviews field."
        )


# ============================================================
# PAGE 6: AVAILABILITY
# ============================================================

elif page == "📅 Availability":

    title_block(
        "Availability & stay patterns",
        "Explore available days, minimum-stay requirements and instant-booking options."
    )

    if availability_col:

        avail = filtered[availability_col].dropna()

        valid_avail = avail[
            avail.between(0, 365)
        ]

        metric_cards([

            (
                "AVG. AVAILABLE DAYS",
                f"{valid_avail.mean():.0f}"
                if not valid_avail.empty
                else "—",
                "Mean for values between 0 and 365 days"
            ),

            (
                "AVAILABLE ALL YEAR",
                f"{int((valid_avail >= 365).sum()):,}",
                "Listings with 365 available days"
            ),

            (
                "NO AVAILABLE DAYS",
                f"{int((valid_avail == 0).sum()):,}",
                "Listings with zero available days"
            ),

            (
                "OUT-OF-RANGE VALUES",
                f"{int((~avail.between(0, 365)).sum()):,}",
                "Values outside the expected 0–365-day range"
            )

        ])


        c1, c2 = st.columns(2)

        with c1:

            if not valid_avail.empty:

                fig = px.histogram(
                    pd.DataFrame({
                        "Available days": valid_avail
                    }),
                    x="Available days",
                    nbins=40,
                    title="Availability distribution (valid 0–365 days)",
                    color_discrete_sequence=[T["accent"]]
                )

                show_chart(
                    fig,
                    T,
                    390,
                    "availability_hist"
                )

            else:

                empty_chart_message(
                    "No valid availability values between 0 and 365 days were found."
                )


        with c2:

            if room_col:

                tmp = filtered[
                    [room_col, availability_col]
                ].dropna().copy()

                tmp = tmp[
                    tmp[availability_col].between(0, 365)
                ]

                if not tmp.empty:

                    avg = (
                        tmp.groupby(room_col)[availability_col]
                        .mean()
                        .reset_index(
                            name="Average available days"
                        )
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
                        T,
                        390,
                        "availability_room"
                    )

                else:

                    empty_chart_message(
                        "No valid availability by room type to display."
                    )


        if minimum_nights_col:

            mins = filtered[minimum_nights_col].dropna()

            mins = mins[mins >= 0]

            if not mins.empty:

                upper = mins.quantile(0.99)

                plot_mins = mins[
                    mins <= upper
                ]

                fig = px.histogram(
                    pd.DataFrame({
                        "Minimum nights": plot_mins
                    }),
                    x="Minimum nights",
                    nbins=40,
                    title="Minimum-night requirements (up to 99th percentile)",
                    color_discrete_sequence=[T["accent2"]]
                )

                show_chart(
                    fig,
                    T,
                    370,
                    "availability_min_nights"
                )


        if C.get("instant_bookable"):

            instant_col = C["instant_bookable"]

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
                hole=0.6,
                title="Instant booking availability",
                color_discrete_sequence=px.colors.qualitative.Set2
            )

            show_chart(
                fig,
                T,
                370,
                "availability_instant"
            )

    else:

        empty_chart_message(
            "Availability analysis requires an availability-days column."
        )


# ============================================================
# PAGE 7: DATA EXPLORER
# ============================================================

elif page == "🔎 Data Explorer":

    title_block(
        "Dataset explorer",
        "Preview, search, filter and export the Airbnb listing records."
    )

    st.markdown(
        "#### Dataset preview"
    )

    st.dataframe(
        data.head(25),
        width="stretch",
        height=360,
        hide_index=True
    )


    st.markdown(
        "#### Filtered data explorer"
    )

    search_text = st.text_input(
        "Search visible records",
        placeholder="Search neighbourhood, room type, host name, policy...",
        key="explorer_search"
    )

    view = filtered.copy()

    if search_text.strip():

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
                        re.escape(search_text.strip()),
                        case=False,
                        na=False
                    )
                )

            view = view[mask]


    st.caption(
        f"{len(view):,} matching records. Table toolbar supports sorting and search."
    )

    page_size = st.selectbox(
        "Rows per page",
        [25, 50, 100, 250, 500],
        index=2,
        key="explorer_page_size"
    )

    total_pages = max(
        1,
        int(np.ceil(len(view) / page_size))
    )

    if st.session_state.get(
        "explorer_page_number",
        1
    ) > total_pages:

        st.session_state["explorer_page_number"] = 1


    page_number = st.number_input(
        "Page",
        min_value=1,
        max_value=total_pages,
        value=1,
        step=1,
        key="explorer_page_number"
    )

    start = (
        int(page_number) - 1
    ) * int(page_size)

    page_df = view.iloc[
        start:start + int(page_size)
    ]

    st.dataframe(
        page_df,
        width="stretch",
        height=500,
        hide_index=True
    )

    st.caption(
        f"Page {int(page_number)} of {total_pages}"
    )


    c1, c2 = st.columns(2)

    with c1:

        download_csv_button(
            "⬇️ Download filtered CSV",
            view,
            "airbnb_filtered_data.csv",
            "download_filtered"
        )

    with c2:

        download_csv_button(
            "⬇️ Download cleaned full dataset",
            cleaned_df,
            "airbnb_cleaned_dataset.csv",
            "download_cleaned"
        )


# ============================================================
# PAGE 8: DATA QUALITY
# ============================================================

elif page == "🧹 Data Quality":

    title_block(
        "Data quality & preparation",
        "Audit missing values, duplicates, column types and values that need attention."
    )

    missing = (
        original_df.isna()
        .sum()
        .rename("Missing values")
        .reset_index()
    )

    missing.columns = [
        "Original column",
        "Missing values"
    ]

    missing["Missing %"] = (
        missing["Missing values"]
        / max(len(original_df), 1)
        * 100
    ).round(2)

    duplicate_count = int(
        original_df.duplicated().sum()
    )

    missing_cells = int(
        original_df.isna().sum().sum()
    )

    missing_pct = (
        missing_cells
        / max(
            original_df.shape[0] * original_df.shape[1],
            1
        )
        * 100
    )

    metric_cards([

        (
            "SOURCE ROWS",
            f"{len(original_df):,}",
            "Rows in uploaded file"
        ),

        (
            "COLUMNS",
            f"{original_df.shape[1]:,}",
            "Columns in uploaded file"
        ),

        (
            "EXACT DUPLICATES",
            f"{duplicate_count:,}",
            "Exact duplicate rows detected in source"
        ),

        (
            "MISSING CELLS",
            f"{missing_cells:,}",
            f"{missing_pct:.2f}% of all source cells"
        )

    ])


    st.markdown("---")

    c1, c2 = st.columns(2)

    with c1:

        missing_top = (
            missing.sort_values(
                "Missing %",
                ascending=True
            )
            .tail(18)
        )

        fig = px.bar(
            missing_top,
            x="Missing %",
            y="Original column",
            orientation="h",
            title="Columns with the most missing values",
            color="Missing %",
            color_continuous_scale="Reds"
        )

        show_chart(
            fig,
            T,
            500,
            "quality_missing"
        )


    with c2:

        numeric_data = data.select_dtypes(
            include=[np.number]
        ).copy()

        # Remove identifiers from the correlation chart.

        for identifier in [
            col("listing_id"),
            col("host_id")
        ]:

            if identifier in numeric_data.columns:

                numeric_data = numeric_data.drop(
                    columns=[identifier]
                )


        if numeric_data.shape[1] >= 2:

            corr = numeric_data.corr(
                numeric_only=True
            )

            fig = px.imshow(
                corr,
                text_auto=".2f",
                aspect="auto",
                title="Correlation between numeric measures",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1
            )

            show_chart(
                fig,
                T,
                500,
                "quality_correlation"
            )

        else:

            empty_chart_message(
                "At least two numeric measure columns are needed for a correlation heatmap."
            )


    st.markdown(
        "#### Missing-value report (original uploaded file)"
    )

    st.dataframe(
        missing.sort_values(
            "Missing values",
            ascending=False
        ),
        width="stretch",
        hide_index=True
    )


    st.markdown(
        "#### Column schema"
    )

    schema = pd.DataFrame({

        "Column": original_df.columns.astype(str),

        "Original data type": [
            str(x)
            for x in original_df.dtypes
        ],

        "Non-null values": [
            int(original_df[c].notna().sum())
            for c in original_df.columns
        ],

        "Unique values": [
            int(original_df[c].nunique(dropna=True))
            for c in original_df.columns
        ]

    })

    st.dataframe(
        schema,
        width="stretch",
        hide_index=True
    )


    st.markdown(
        "#### Summary statistics"
    )

    summary_stats = (
        data.describe(include="all")
        .T
        .reset_index()
        .rename(columns={"index": "Column"})
    )

    st.dataframe(
        summary_stats,
        width="stretch",
        hide_index=True
    )


    st.markdown(
        "#### Data checks and unusual values"
    )

    checks = []


    if minimum_nights_col:

        checks.append({

            "Check": "Negative minimum-night values",

            "Records": int(
                (data[minimum_nights_col] < 0).sum()
            ),

            "Expected rule": "Minimum nights should not be negative"

        })


    if availability_col:

        checks.append({

            "Check": "Availability outside 0–365",

            "Records": int(
                (
                    data[availability_col].notna()
                    & ~data[availability_col].between(0, 365)
                ).sum()
            ),

            "Expected rule": "Availability should normally be between 0 and 365 days"

        })


    if last_review_col:

        checks.append({

            "Check": "Last-review dates after today",

            "Records": int(
                (
                    data[last_review_col]
                    > pd.Timestamp.today().normalize()
                ).sum()
            ),

            "Expected rule": "Review dates should not be in the future"

        })


    checks.append({

        "Check": "Rows removed from cleaned export",

        "Records": int(
            len(original_df) - len(cleaned_df)
        ),

        "Expected rule": "Exact duplicate rows removed from cleaned export only"

    })


    st.dataframe(
        pd.DataFrame(checks),
        width="stretch",
        hide_index=True
    )


    duplicate_rows = original_df[
        original_df.duplicated(keep=False)
    ]

    with st.expander(
        "View duplicate rows (up to 250 rows displayed)"
    ):

        st.dataframe(
            duplicate_rows.head(250),
            width="stretch",
            height=360,
            hide_index=True
        )


    c1, c2 = st.columns(2)

    with c1:

        download_csv_button(
            "⬇️ Download missing-value report",
            missing,
            "airbnb_missing_values_report.csv",
            "download_missing_report"
        )

    with c2:

        download_csv_button(
            "⬇️ Download cleaned dataset",
            cleaned_df,
            "airbnb_cleaned_dataset.csv",
            "download_cleaned_quality"
        )


# ============================================================
# PAGE 9: BUSINESS INSIGHTS
# ============================================================

elif page == "💡 Insights":

    title_block(
        "Business insights",
        "Insights below are calculated from the currently filtered Airbnb records."
    )

    insights = []


    if borough_col:

        counts = filtered[borough_col].dropna().value_counts()

        if not counts.empty:

            insights.append((
                "Largest listing concentration",
                f"{counts.index[0]} has the most listings ({int(counts.iloc[0]):,}) in the current selection."
            ))


    if room_col:

        counts = filtered[room_col].dropna().value_counts()

        if not counts.empty:

            share = (
                counts.iloc[0]
                / max(counts.sum(), 1)
                * 100
            )

            insights.append((
                "Most common room type",
                f"{counts.index[0]} is the leading room type with {int(counts.iloc[0]):,} listings ({share:.1f}% of classified listings)."
            ))


    if neighbourhood_col:

        counts = filtered[neighbourhood_col].dropna().value_counts()

        if not counts.empty:

            insights.append((
                "Leading neighbourhood",
                f"{counts.index[0]} has the highest listing count ({int(counts.iloc[0]):,}) in the current selection."
            ))


    if borough_col and price_col:

        avgs = safe_group_mean(
            filtered,
            borough_col,
            price_col,
            "Average price"
        )

        if not avgs.empty:

            insights.append((
                "Highest average-priced area",
                f"{avgs.iloc[0][borough_col]} has the highest average nightly price at {money(avgs.iloc[0]['Average price'])}."
            ))


    if price_col and filtered[price_col].notna().any():

        p = filtered[price_col].dropna()

        q1 = p.quantile(.25)
        q3 = p.quantile(.75)

        iqr = q3 - q1

        outlier_count = int(
            (
                (p < q1 - 1.5 * iqr)
                | (p > q3 + 1.5 * iqr)
            ).sum()
        )

        insights.append((
            "Typical nightly price",
            f"The median nightly price is {money(p.median())}; the middle 50% of listings range from {money(q1)} to {money(q3)}."
        ))

        insights.append((
            "Price outliers",
            f"The IQR method flags {outlier_count:,} listings with prices outside the usual middle-range pattern. These are flagged for review, not automatically deleted."
        ))


    if rating_col and filtered[rating_col].notna().any():

        insights.append((
            "Average guest rating",
            f"The average available rating is {filtered[rating_col].mean():.2f} out of 5 across {filtered[rating_col].notna().sum():,} listings with a rating."
        ))


    if reviews_col and filtered[reviews_col].notna().any():

        best_review = filtered.loc[
            filtered[reviews_col].idxmax()
        ]

        listing_label = (
            str(best_review[col("listing_name")])
            if (
                col("listing_name")
                and pd.notna(best_review[col("listing_name")])
            )
            else "Listing name unavailable"
        )

        insights.append((
            "Highest review count",
            f"The listing with the most reviews is “{listing_label}” with {int(best_review[reviews_col]):,} reviews."
        ))


    if insights:

        for heading, body in insights:

            safe_heading = html.escape(
                str(heading)
            )

            safe_body = html.escape(
                str(body)
            )

            st.markdown(
                f"""
                <div class="insight-card">

                    <div class="insight-title">
                        {safe_heading}
                    </div>

                    <div class="insight-text">
                        {safe_body}
                    </div>

                </div>
                """,
                unsafe_allow_html=True
            )

    else:

        empty_chart_message(
            "There are not enough compatible fields to calculate business insights from this upload."
        )


    st.markdown("---")

    summary_rows = [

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
            "Value": int(original_df.duplicated().sum())
        }

    ]

    summary_df = pd.DataFrame(
        summary_rows
    )

    download_csv_button(
        "⬇️ Download analysis summary",
        summary_df,
        "airbnb_analysis_summary.csv",
        "download_summary"
    )


# ============================================================
# 12. FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    f"""
    <div class='small-note'>
        Airbnb Market Intelligence ·
        {len(filtered):,} filtered records ·
        Source: {html.escape(source_name)} ·
        Built with Streamlit, Pandas and Plotly
    </div>
    """,
    unsafe_allow_html=True
)
