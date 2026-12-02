
import html
import io
import re
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

# ============================================================
# AIRBNB PROPERTY INTELLIGENCE
# Left sidebar: upload, dropdown navigation, filters, themes
# Centre: page-specific analysis
# Right: dynamically calculated insights
# ============================================================

st.set_page_config(
    page_title="Airbnb Property Intelligence",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = [
    "Overview Dashboard",
    "Location & Listings Analysis",
    "Pricing Analysis",
    "Room Type & Property Analysis",
    "Host Analysis",
    "Customer Preferences",
    "Reviews & Ratings Analysis",
    "Availability Analysis",
    "Outliers & Anomaly Detection",
    "Data Explorer",
    "Data Cleaning & Quality",
    "Insights & Recommendations",
    "Reports & Downloads",
]

ACCENTS = {
    "Emerald": "#2FD0A3",
    "Teal": "#35C5C8",
    "Gold": "#E8B95B",
    "Coral": "#F28B79",
}

PALETTES = {
    "Emerald & Teal": ["#2FD0A3", "#35C5C8", "#4C9FE8", "#8A83E8", "#E8B95B", "#F28B79"],
    "Vivid": px.colors.qualitative.Bold,
    "Pastel": px.colors.qualitative.Pastel,
    "Sunset": ["#F28B79", "#E8B95B", "#CB78A8", "#8A83E8", "#4C9FE8"],
    "Ocean": ["#155E75", "#0E7490", "#0891B2", "#38BDF8", "#818CF8", "#A78BFA"],
}

ALIASES = {
    "listing_id": ["id", "listing_id"],
    "listing_name": ["name", "listing_name"],
    "host_id": ["host_id", "hostid"],
    "host_name": ["host_name", "hostname"],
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
    "reviews": ["number_of_reviews", "reviews_count", "number_reviews"],
    "last_review": ["last_review", "review_date"],
    "reviews_per_month": ["reviews_per_month"],
    "rating": ["review_rate_number", "review_rating", "rating"],
    "host_listing_count": ["calculated_host_listings_count", "host_listings_count"],
    "availability": ["availability_365", "availability_days", "availability"],
    "house_rules": ["house_rules"],
    "license": ["license"],
}


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def norm_col(value):
    return re.sub(
        r"_+",
        "_",
        re.sub(
            r"[^a-z0-9]+",
            "_",
            str(value).strip().lower()
        )
    ).strip("_")


def normalize_headers(frame):
    out = frame.copy()
    out.columns = [norm_col(c) for c in out.columns]
    return out


def find_col(frame, candidates):
    for candidate in candidates:
        key = norm_col(candidate)
        if key in frame.columns:
            return key
    return None


def parse_number(series):
    text = series.astype("string").str.strip()
    text = text.str.replace(r"[$,£€₹\s]", "", regex=True)
    text = text.str.replace(r"[^0-9.\-]", "", regex=True)
    return pd.to_numeric(text, errors="coerce")


@st.cache_data(show_spinner=False, max_entries=3)
def read_csv_bytes(blob):
    try:
        frame = pd.read_csv(
            io.BytesIO(blob),
            low_memory=False,
            encoding="utf-8-sig"
        )
    except UnicodeDecodeError:
        frame = pd.read_csv(
            io.BytesIO(blob),
            low_memory=False,
            encoding="latin-1"
        )

    if frame.shape[1] == 1:
        try:
            alternative = pd.read_csv(
                io.BytesIO(blob),
                sep=";",
                low_memory=False,
                encoding="utf-8-sig"
            )
            if alternative.shape[1] > 1:
                frame = alternative
        except Exception:
            pass

    return frame


def money(value):
    return "—" if pd.isna(value) else f"${value:,.0f}"


def fmt(value, digits=0):
    return "—" if pd.isna(value) else f"{value:,.{digits}f}"


def style_fig(fig, theme, palette, height=390):
    fig.update_layout(
        template=theme["plot"],
        height=height,
        margin=dict(l=18, r=18, t=58, b=22),
        font=dict(
            family="Inter, Arial, sans-serif",
            color=theme["text"],
            size=12
        ),
        title=dict(
            font=dict(size=16, color=theme["text"]),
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
        ),
        colorway=palette,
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


def show_chart(fig, theme, palette, height=390, key=None):
    style_fig(fig, theme, palette, height)
    st.plotly_chart(
        fig,
        width="stretch",
        config={
            "displaylogo": False,
            "responsive": True
        },
        key=key,
    )


def page_heading(title, subtitle):
    st.markdown(
        '<div class="eyebrow">PROPERTY INTELLIGENCE</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="page-title">' + html.escape(title) + '</div>',
        unsafe_allow_html=True
    )
    st.caption(subtitle)


def metric_row(items):
    if not items:
        return

    columns = st.columns(len(items))

    for box, (label, value, hint) in zip(columns, items):
        with box:
            st.metric(label, value, help=hint)


def empty_state(message):
    st.info(message)


def group_mean(frame, group_col, value_col, output="Average"):
    if not group_col or not value_col:
        return pd.DataFrame()

    valid = frame[[group_col, value_col]].dropna()

    if valid.empty:
        return pd.DataFrame()

    return (
        valid.groupby(group_col)[value_col]
        .mean()
        .sort_values(ascending=False)
        .rename(output)
        .reset_index()
    )


def unique_options(series):
    return sorted(
        series.dropna().astype(str).unique().tolist(),
        key=str.casefold
    )


def build_cleaned(
    frame,
    remove_duplicates=True,
    fix_locations=True,
    fill_categories=False,
    invalidate_bad=True
):
    out = frame.copy()

    if remove_duplicates:
        out = out.drop_duplicates(keep="first").copy()

    if fix_locations and "borough" in out.columns:
        out["borough"] = out["borough"].replace({
            "manhatan": "Manhattan",
            "Manhatan": "Manhattan",
            "brookln": "Brooklyn",
            "Brookln": "Brooklyn",
        })

    if fill_categories:
        for c in [
            "listing_name",
            "host_name",
            "host_verified",
            "borough",
            "neighbourhood",
            "room_type",
            "instant_bookable",
            "cancellation_policy"
        ]:
            if c in out.columns:
                out[c] = out[c].fillna("Unknown")

    if invalidate_bad:

        if "minimum_nights" in out.columns:
            out.loc[
                out["minimum_nights"] < 0,
                "minimum_nights"
            ] = np.nan

        if "availability" in out.columns:
            out.loc[
                ~out["availability"].between(0, 365),
                "availability"
            ] = np.nan

        if "rating" in out.columns:
            out.loc[
                ~out["rating"].between(1, 5),
                "rating"
            ] = np.nan

        if "latitude" in out.columns:
            out.loc[
                ~out["latitude"].between(-90, 90),
                "latitude"
            ] = np.nan

        if "longitude" in out.columns:
            out.loc[
                ~out["longitude"].between(-180, 180),
                "longitude"
            ] = np.nan

    return out


def build_outlier_report(frame, selected_columns):
    rows = []
    flags = pd.Series(False, index=frame.index)

    valid_cols = [
        c for c in selected_columns
        if c in frame.columns
        and pd.api.types.is_numeric_dtype(frame[c])
    ]

    for c in valid_cols:

        values = frame[c].dropna()

        if len(values) < 4:
            continue

        q1 = values.quantile(.25)
        q3 = values.quantile(.75)
        iqr = q3 - q1

        low = q1 - 1.5 * iqr
        high = q3 + 1.5 * iqr

        flag = (
            frame[c].notna()
            & (
                (frame[c] < low)
                | (frame[c] > high)
            )
        )

        count = int(flag.sum())
        flags |= flag

        rows.append({
            "Column": c,
            "Valid values": int(len(values)),
            "Lower bound": low,
            "Upper bound": high,
            "Outlier count": count,
            "Outlier %": round(
                count / max(len(values), 1) * 100,
                2
            ),
        })

    return pd.DataFrame(rows), flags


def download_frame(label, frame, filename, key):
    st.download_button(
        label,
        data=frame.to_csv(index=False).encode("utf-8-sig"),
        file_name=filename,
        mime="text/csv",
        width="stretch",
        key=key,
    )


# ============================================================
# SIDEBAR: UPLOAD, NAVIGATION, SETTINGS
# ============================================================

with st.sidebar:

    st.markdown(
        '<div class="brand"><span class="brand-icon">⌂</span>'
        '<div><b>AIRBNB</b><small>PROPERTY INTELLIGENCE</small></div></div>',
        unsafe_allow_html=True,
    )

    st.caption("HOSPITALITY ANALYTICS WORKSPACE")
    st.markdown("### 📂 CSV Upload")

    uploaded = st.file_uploader(
        "Upload Airbnb CSV",
        type=["csv"],
        key="airbnb_upload",
        help="Upload your Airbnb_Open_Data.csv file.",
    )

    if uploaded is not None:
        st.success(f"Loaded: {uploaded.name}")

    st.markdown("---")
    st.markdown("### 🧭 Navigation")

    selected_page = st.selectbox(
        "Select analysis page",
        PAGES,
        index=0,
        key="airbnb_page_nav",
    )

    st.markdown("---")
    st.markdown("### 🎨 Theme settings")

    mode = st.selectbox(
        "Appearance",
        ["Dark Mode", "Light Mode"],
        index=0,
        key="airbnb_mode"
    )

    accent_name = st.selectbox(
        "Accent colour",
        list(ACCENTS.keys()),
        index=0,
        key="airbnb_accent"
    )

    palette_name = st.selectbox(
        "Graph colour palette",
        list(PALETTES.keys()),
        index=0,
        key="airbnb_palette"
    )


# ============================================================
# LOAD DATA
# ============================================================

raw = None
source_name = None

if uploaded is not None:

    try:
        raw = read_csv_bytes(uploaded.getvalue())
        source_name = uploaded.name

    except Exception as exc:
        st.error(f"Could not read the uploaded CSV: {exc}")
        st.stop()

else:

    candidates = [
        Path("Airbnb_Open_Data.csv"),
        Path("Airbnb_Open_Data(1).csv"),
        Path("Datasets/Airbnb_Open_Data.csv"),
        Path("Datasets/Airbnb_Open_Data(1).csv"),
        Path("../Datasets/Airbnb_Open_Data.csv"),
        Path("../Datasets/Airbnb_Open_Data(1).csv"),
    ]

    local_file = next(
        (p for p in candidates if p.is_file()),
        None
    )

    if local_file:

        try:
            raw = read_csv_bytes(local_file.read_bytes())
            source_name = local_file.name

        except Exception as exc:
            st.error(
                f"Could not read {local_file.name}: {exc}"
            )
            st.stop()


# ============================================================
# THEME CONFIGURATION
# ============================================================

if mode == "Dark Mode":

    theme = {
        "bg": "#0B1220",
        "panel": "#121D2E",
        "panel2": "#1A2A40",
        "text": "#F4F7FB",
        "muted": "#AAB8CA",
        "border": "#2A3A52",
        "plot": "plotly_dark",
    }

else:

    theme = {
        "bg": "#F2F5F8",
        "panel": "#FFFFFF",
        "panel2": "#F6F8FB",
        "text": "#172B40",
        "muted": "#586B80",
        "border": "#DCE4ED",
        "plot": "plotly_white",
    }

ACCENT = ACCENTS[accent_name]
PALETTE = PALETTES[palette_name]


# ============================================================
# CSS - PLAIN STRING TO AVOID TRIPLE-QUOTE F-STRING ERRORS
# ============================================================

css = """
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap');

.stApp {
    background:__BG__;
    color:__TEXT__;
    font-family:'DM Sans',Arial,sans-serif;
}

[data-testid="stHeader"] {
    background:transparent;
}

.block-container {
    max-width:1780px;
    padding-top:1rem;
    padding-bottom:2.8rem;
}

[data-testid="stSidebar"] {
    background:__PANEL__;
    border-right:1px solid __BORDER__;
}

[data-testid="stSidebar"] * {
    color:__TEXT__;
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {
    color:__MUTED__ !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background:__PANEL2__ !important;
    border-color:__BORDER__ !important;
}

[data-testid="stSidebar"] [data-baseweb="select"] * {
    color:__TEXT__ !important;
}

[data-testid="stFileUploaderDropzone"] {
    background:__PANEL2__ !important;
    border:1px dashed __ACCENT__ !important;
}

[data-testid="stFileUploaderDropzone"] * {
    color:__TEXT__ !important;
}

[data-testid="stMetric"] {
    background:__PANEL__;
    border:1px solid __BORDER__;
    border-radius:15px;
    padding:14px 16px;
    min-height:106px;
    box-shadow:0 7px 22px rgba(0,0,0,.07);
}

[data-testid="stMetricLabel"] p {
    color:__MUTED__ !important;
    font-weight:700;
    font-size:.74rem;
    letter-spacing:.03em;
}

[data-testid="stMetricValue"] {
    color:__TEXT__ !important;
    font-family:'Manrope',Arial,sans-serif;
}

[data-testid="stPlotlyChart"] {
    background:__PANEL__;
    border:1px solid __BORDER__;
    border-radius:14px;
    padding:6px;
}

[data-testid="stDataFrame"] {
    border:1px solid __BORDER__;
    border-radius:12px;
    overflow:hidden;
}

[data-baseweb="select"] > div {
    background:__PANEL2__ !important;
    border-color:__BORDER__ !important;
}

[data-baseweb="select"] * {
    color:__TEXT__ !important;
}

[data-baseweb="popover"],
[data-baseweb="menu"],
[role="listbox"] {
    background:__PANEL2__ !important;
    color:__TEXT__ !important;
}

[role="option"] {
    background:__PANEL2__ !important;
    color:__TEXT__ !important;
}

[role="option"]:hover {
    background:__BORDER__ !important;
}

[data-baseweb="tag"] {
    background:__PANEL2__ !important;
    color:__TEXT__ !important;
}

input, textarea {
    background:__PANEL2__ !important;
    color:__TEXT__ !important;
    border-color:__BORDER__ !important;
}

.eyebrow {
    color:__ACCENT__;
    font-size:.68rem;
    font-weight:800;
    letter-spacing:.17em;
    margin-top:.35rem;
}

.page-title {
    color:__TEXT__ !important;
    font-family:'Manrope',Arial,sans-serif;
    font-size:1.55rem;
    margin:.12rem 0 .3rem;
}

.hero {
    padding:30px 32px;
    border-radius:21px;
    margin:0 0 18px;
    border:1px solid __BORDER__;
    background:
        linear-gradient(
            100deg,
            rgba(5,17,29,.91),
            rgba(5,17,29,.70)
        ),
        url(
        'https://images.unsplash.com/photo-1511818966892-d7d671e672a2?auto=format&fit=crop&w=1600&q=80'
        ) center/cover,
        linear-gradient(115deg,#142B3C,#214B50);
    box-shadow:0 16px 44px rgba(0,0,0,.14);
}

.hero h1 {
    color:#FFFFFF !important;
    font-size:clamp(1.8rem,2.7vw,2.55rem);
    line-height:1.12;
    margin:.45rem 0 .5rem;
}

.hero p {
    color:#E8EFF5 !important;
    font-size:.95rem;
    max-width:940px;
    margin:0;
}

.hero-kicker {
    color:#65E0BE;
    font-weight:800;
    letter-spacing:.18em;
    font-size:.68rem;
}

.brand {
    display:flex;
    align-items:center;
    gap:10px;
    margin:2px 0 4px;
}

.brand-icon {
    display:flex;
    width:38px;
    height:38px;
    align-items:center;
    justify-content:center;
    background:__ACCENT__;
    color:#08251F !important;
    border-radius:12px;
    font-size:1.35rem;
    font-weight:900;
}

.brand b {
    display:block;
    color:__TEXT__ !important;
    letter-spacing:.12em;
    font-size:1rem;
}

.brand small {
    display:block;
    color:__ACCENT__ !important;
    letter-spacing:.13em;
    font-size:.56rem;
    font-weight:800;
}

.insight-box {
    background:__PANEL__;
    border:1px solid __BORDER__;
    border-left:3px solid __ACCENT__;
    border-radius:11px;
    padding:10px 11px;
    margin:7px 0;
}

.insight-box b {
    color:__TEXT__;
    font-size:.79rem;
    display:block;
    margin-bottom:3px;
}

.insight-box span {
    color:__MUTED__;
    font-size:.75rem;
    line-height:1.45;
}

.right-title {
    font-size:1.05rem;
    color:__TEXT__;
    font-weight:800;
    font-family:'Manrope',Arial,sans-serif;
}

.stButton button,
.stDownloadButton button {
    border-radius:9px;
    font-weight:700;
}

hr {
    border-color:__BORDER__;
}
"""

for token, value in {
    "__BG__": theme["bg"],
    "__TEXT__": theme["text"],
    "__PANEL__": theme["panel"],
    "__PANEL2__": theme["panel2"],
    "__MUTED__": theme["muted"],
    "__BORDER__": theme["border"],
    "__ACCENT__": ACCENT,
}.items():
    css = css.replace(token, value)

st.markdown(
    "<style>" + css + "</style>",
    unsafe_allow_html=True
)


# ============================================================
# WELCOME / DATA PREPARATION
# ============================================================

if raw is None:

    st.markdown(
        '<div class="hero">'
        '<div class="hero-kicker">AIRBNB PROPERTY INTELLIGENCE</div>'
        '<h1>Understand your property market.</h1>'
        '<p>Upload an Airbnb CSV from the left sidebar to explore '
        'locations, prices, property types, hosts, reviews and availability.</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.info(
        "Upload your Airbnb CSV using the uploader at the top of the left sidebar."
    )

    st.stop()


if raw.empty or raw.shape[1] == 0:

    st.error("The selected CSV is empty or has no readable columns.")
    st.stop()


source = raw.copy()
df = normalize_headers(raw)

COL = {
    role: find_col(df, aliases)
    for role, aliases in ALIASES.items()
}


# Rename detected fields to stable canonical names.
for role, found in list(COL.items()):

    if found and found != role and role not in df.columns:

        df = df.rename(columns={found: role})
        COL[role] = role

    elif role in df.columns:

        COL[role] = role


# Numeric conversion.
for role in [
    "latitude",
    "longitude",
    "construction_year",
    "price",
    "service_fee",
    "minimum_nights",
    "reviews",
    "reviews_per_month",
    "rating",
    "host_listing_count",
    "availability"
]:

    c = COL.get(role)

    if c and c in df.columns:
        df[c] = parse_number(df[c])


if COL.get("last_review"):

    df[COL["last_review"]] = pd.to_datetime(
        df[COL["last_review"]],
        errors="coerce"
    )


for c in df.select_dtypes(
    include=["object", "string"]
).columns:

    df[c] = (
        df[c]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )


if COL.get("borough"):

    df[COL["borough"]] = df[COL["borough"]].replace({
        "manhatan": "Manhattan",
        "Manhatan": "Manhattan",
        "brookln": "Brooklyn",
        "Brookln": "Brooklyn"
    })


# Preserve source data; exclude exact duplicates in analysis by default.
analysis_base = df.drop_duplicates(keep="first").copy()


# ============================================================
# SIDEBAR: DATASET INFO AND FILTERS
# ============================================================

with st.sidebar:

    st.markdown("---")
    st.markdown("### 📁 Dataset information")

    st.write(f"**File:** {source_name}")
    st.write(f"**Rows:** {len(source):,}")
    st.write(f"**Columns:** {source.shape[1]}")
    st.write(
        f"**Exact duplicates:** {int(source.duplicated().sum()):,}"
    )

    st.markdown("---")
    st.markdown("### 🎚️ Filters")

    if st.button(
        "↺ Reset filters",
        width="stretch",
        key="reset_all_filters"
    ):

        for state_key in list(st.session_state.keys()):

            if (
                state_key.startswith("filter_")
                or state_key == "enable_date_filter"
            ):
                del st.session_state[state_key]

        st.rerun()


filtered = analysis_base.copy()

with st.sidebar:

    for role, label in [
        ("borough", "Neighbourhood group"),
        ("neighbourhood", "Neighbourhood"),
        ("room_type", "Room type"),
        ("host_verified", "Host verification"),
        ("instant_bookable", "Instant bookable"),
        ("cancellation_policy", "Cancellation policy"),
    ]:

        c = COL.get(role)

        if c and c in filtered.columns:

            options = unique_options(analysis_base[c])

            selected = st.multiselect(
                label,
                options,
                default=[],
                key=f"filter_{role}",
                help="Leave empty to include all available values."
            )

            if selected:

                filtered = filtered[
                    filtered[c].astype("string").isin(selected)
                ]


    pcol = COL.get("price")

    if pcol and analysis_base[pcol].notna().any():

        pmin = float(analysis_base[pcol].min())
        pmax = float(analysis_base[pcol].max())

        if pmin < pmax:

            price_range = st.slider(
                "Nightly price ($)",
                pmin,
                pmax,
                (pmin, pmax),
                key="filter_price"
            )

            filtered = filtered[
                filtered[pcol].isna()
                | filtered[pcol].between(*price_range)
            ]


    rcol = COL.get("rating")

    if rcol and analysis_base[rcol].notna().any():

        rmin = float(analysis_base[rcol].min())
        rmax = float(analysis_base[rcol].max())

        if rmin < rmax:

            rating_range = st.slider(
                "Rating",
                rmin,
                rmax,
                (rmin, rmax),
                key="filter_rating"
            )

            filtered = filtered[
                filtered[rcol].isna()
                | filtered[rcol].between(*rating_range)
            ]


    acol = COL.get("availability")

    if acol and analysis_base[acol].notna().any():

        amin = float(analysis_base[acol].min())
        amax = float(analysis_base[acol].max())

        if amin < amax:

            avail_range = st.slider(
                "Availability days",
                amin,
                amax,
                (amin, amax),
                key="filter_availability"
            )

            filtered = filtered[
                filtered[acol].isna()
                | filtered[acol].between(*avail_range)
            ]


    dcol = COL.get("last_review")

    if dcol and analysis_base[dcol].notna().sum() > 1:

        if st.checkbox(
            "Filter by last review date",
            value=False,
            key="enable_date_filter"
        ):

            date_values = analysis_base[dcol].dropna()

            date_range = st.date_input(
                "Review date range",
                value=(
                    date_values.min().date(),
                    date_values.max().date()
                ),
                key="filter_dates"
            )

            if (
                isinstance(date_range, (tuple, list))
                and len(date_range) == 2
            ):

                start_date, end_date = date_range

                filtered = filtered[
                    filtered[dcol].isna()
                    | filtered[dcol].dt.date.between(
                        start_date,
                        end_date
                    )
                ]


    st.caption(
        f"Filtered records: {len(filtered):,} / {len(analysis_base):,}"
    )


if filtered.empty:

    st.warning(
        "No records match the selected filters. Reset or widen the sidebar filters."
    )

    st.stop()


# ============================================================
# CANONICAL FIELD REFERENCES
# ============================================================

price_col = COL.get("price")
fee_col = COL.get("service_fee")
borough_col = COL.get("borough")
hood_col = COL.get("neighbourhood")
room_col = COL.get("room_type")
host_id_col = COL.get("host_id")
host_name_col = COL.get("host_name")
verified_col = COL.get("host_verified")
reviews_col = COL.get("reviews")
rpm_col = COL.get("reviews_per_month")
rating_col = COL.get("rating")
last_review_col = COL.get("last_review")
avail_col = COL.get("availability")
min_nights_col = COL.get("minimum_nights")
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

avg_reviews = (
    filtered[reviews_col].mean()
    if reviews_col else np.nan
)

avg_rating = (
    filtered[rating_col].mean()
    if rating_col else np.nan
)

if avail_col:

    valid_availability = filtered[avail_col].where(
        filtered[avail_col].between(0, 365)
    )

    avg_availability = valid_availability.mean()

else:

    avg_availability = np.nan


# ============================================================
# HERO
# ============================================================

st.markdown(
    '<div class="hero">'
    '<div class="hero-kicker">AIRBNB PROPERTY INTELLIGENCE</div>'
    '<h1>Airbnb Property Analytics</h1>'
    '<p>Explore neighbourhood demand, property pricing, room types, '
    'host performance and guest review signals through one connected '
    'hospitality analytics workspace.</p></div>',
    unsafe_allow_html=True,
)

st.caption(
    f"Source: {source_name} · {len(filtered):,} filtered listings · "
    "Exact duplicates are excluded from default analysis."
)


# ============================================================
# INSIGHTS FUNCTION: LIVE RIGHT PANEL
# ============================================================

def render_insights(frame, current_page):

    st.markdown(
        '<div class="right-title">✨ Live insights</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"Calculated from {len(frame):,} filtered listings"
    )

    def card(label, detail):

        st.markdown(
            '<div class="insight-box"><b>' + html.escape(str(label)) +
            '</b><span>' + html.escape(str(detail)) + '</span></div>',
            unsafe_allow_html=True
        )


    if borough_col:

        counts = frame[borough_col].dropna().value_counts()

        if not counts.empty:

            share = counts.iloc[0] / max(counts.sum(), 1) * 100

            card(
                "📍 Top neighbourhood group",
                f"{counts.index[0]}: {int(counts.iloc[0]):,} listings "
                f"({share:.1f}% of classified records)."
            )


    if hood_col:

        counts = frame[hood_col].dropna().value_counts()

        if not counts.empty:

            card(
                "🏘️ Leading neighbourhood",
                f"{counts.index[0]} has {int(counts.iloc[0]):,} listings."
            )


    if room_col:

        counts = frame[room_col].dropna().value_counts()

        if not counts.empty:

            card(
                "🏠 Most common room type",
                f"{counts.index[0]} appears in {int(counts.iloc[0]):,} listings."
            )


    area_col = hood_col or borough_col

    if area_col and price_col:

        avg = group_mean(
            frame,
            area_col,
            price_col,
            "Average price"
        )

        if not avg.empty:

            card(
                "💰 Highest average price",
                f"{avg.iloc[0][area_col]}: "
                f"{money(avg.iloc[0]['Average price'])} per night."
            )

            if len(avg) > 1:

                card(
                    "🪙 Lowest average price",
                    f"{avg.iloc[-1][area_col]}: "
                    f"{money(avg.iloc[-1]['Average price'])} per night."
                )


    if hood_col and reviews_col:

        rev = (
            frame.dropna(subset=[hood_col, reviews_col])
            .groupby(hood_col)[reviews_col]
            .sum()
            .sort_values(ascending=False)
        )

        if not rev.empty:

            card(
                "⭐ Most reviewed neighbourhood",
                f"{rev.index[0]} has {int(rev.iloc[0]):,} combined listing reviews."
            )


    if room_col and rating_col:

        rated = group_mean(
            frame,
            room_col,
            rating_col,
            "Average rating"
        )

        if not rated.empty:

            card(
                "🏅 Highest-rated property type",
                f"{rated.iloc[0][room_col]} averages "
                f"{rated.iloc[0]['Average rating']:.2f}/5."
            )


    if verified_col:

        values = frame[verified_col].astype("string").str.lower()

        verified_count = int(
            values.isin(["verified", "true", "yes", "1"]).sum()
        )

        labelled = int(values.notna().sum())

        if labelled:

            card(
                "🛡️ Host verification",
                f"{verified_count:,} verified labels among {labelled:,} "
                f"non-missing values ({verified_count / labelled * 100:.1f}%)."
            )


    if price_col and frame[price_col].notna().any():

        p = frame[price_col].dropna()

        card(
            "📊 Pricing pattern",
            f"Mean {money(p.mean())}; median {money(p.median())}."
        )


    if avail_col:

        a = frame[avail_col].dropna()
        a = a[a.between(0, 365)]

        if not a.empty:

            card(
                "📅 Availability signal",
                f"Mean valid listed availability: {a.mean():.0f} days. Not occupancy."
            )


    st.divider()
    st.caption("Interpretation limits")

    st.caption(
        "Review counts and availability are listing signals. They do not represent "
        "confirmed bookings, unique guests, occupancy or revenue."
    )

    if current_page in [
        "Customer Preferences",
        "Availability Analysis"
    ]:

        st.info(
            "Use reviews and availability only as proxies, "
            "not booking or occupancy measures."
        )


# ============================================================
# THREE-COLUMN APP: CENTRE + RIGHT INSIGHTS
# ============================================================

main_col, insights_col = st.columns(
    [0.735, 0.265],
    gap="large"
)

with main_col:

    # --------------------------------------------------------
    # 1. OVERVIEW
    # --------------------------------------------------------

    if selected_page == "Overview Dashboard":

        page_heading(
            "Overview Dashboard",
            "A snapshot of Airbnb listings, hosts, prices and guest signals."
        )

        cards = [
            (
                "🏡 TOTAL LISTINGS",
                f"{len(filtered):,}",
                "Non-duplicate listings after filters"
            ),
        ]

        if host_id_col:
            cards.append((
                "👤 TOTAL HOSTS",
                fmt(unique_hosts),
                "Distinct host identifiers"
            ))

        if hood_col:
            cards.append((
                "📍 NEIGHBOURHOODS",
                f"{filtered[hood_col].nunique(dropna=True):,}",
                "Unique neighbourhood labels"
            ))

        if price_col:
            cards.append((
                "💰 AVERAGE PRICE",
                money(avg_price),
                "Average nightly listing price"
            ))

        if reviews_col:
            cards.append((
                "⭐ AVG. REVIEWS",
                fmt(avg_reviews, 1),
                "Average review count per listing"
            ))

        if rating_col:
            cards.append((
                "🏅 AVG. RATING",
                f"{avg_rating:.2f}/5" if pd.notna(avg_rating) else "—",
                "Mean recorded listing rating"
            ))

        if verified_col:

            v = (
                filtered[verified_col]
                .astype("string")
                .str.lower()
                .isin(["verified", "true", "yes", "1"])
            )

            cards.append((
                "🛡️ VERIFIED LABELS",
                f"{int(v.sum()):,}",
                "Listings marked verified"
            ))

        if avail_col:
            cards.append((
                "📅 AVG. AVAILABILITY",
                f"{avg_availability:.0f} days"
                if pd.notna(avg_availability) else "—",
                "Mean valid 0–365 day availability"
            ))

        metric_row(cards[:4])

        if len(cards) > 4:
            metric_row(cards[4:8])


        st.markdown("#### Project overview")

        st.write(
            "This dashboard studies Airbnb listing distribution, nightly pricing, "
            "property types, host attributes, review activity and calendar availability. "
            "All reported metrics are calculated from the uploaded dataset and "
            "update with the sidebar filters."
        )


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
                    hole=.58,
                    title="Property mix by room type",
                    color_discrete_sequence=PALETTE
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="percent+label"
                )

                show_chart(
                    fig, theme, PALETTE, 370, "overview_room"
                )

            else:

                empty_state(
                    "Room type column is unavailable."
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
                    title="Listing distribution by area",
                    color="Listings",
                    color_continuous_scale="Tealgrn"
                )

                show_chart(
                    fig, theme, PALETTE, 370, "overview_area"
                )

            else:

                empty_state(
                    "Neighbourhood group column is unavailable."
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
                    color_discrete_sequence=[ACCENTS["Emerald"]]
                )

                fig.update_xaxes(
                    title="Price (USD)"
                )

                show_chart(
                    fig, theme, PALETTE, 370, "overview_price"
                )

            else:

                empty_state(
                    "Valid price values are unavailable."
                )


        with c2:

            if reviews_col and filtered[reviews_col].notna().any():

                fig = px.histogram(
                    filtered.dropna(subset=[reviews_col]),
                    x=reviews_col,
                    nbins=40,
                    title="Review count distribution",
                    color_discrete_sequence=[ACCENTS["Gold"]]
                )

                show_chart(
                    fig, theme, PALETTE, 370, "overview_reviews"
                )

            else:

                empty_state(
                    "Review count values are unavailable."
                )


    # --------------------------------------------------------
    # 2. LOCATION
    # --------------------------------------------------------

    elif selected_page == "Location & Listings Analysis":

        page_heading(
            "Location & Listings Analysis",
            "Listing concentration, neighbourhood mix and geographic distribution."
        )

        if borough_col:

            counts = filtered[borough_col].dropna().value_counts()

            if not counts.empty:

                metric_row([
                    (
                        "MOST LISTED GROUP",
                        str(counts.index[0]),
                        f"{int(counts.iloc[0]):,} listings"
                    ),
                    (
                        "LEAST LISTED GROUP",
                        str(counts.index[-1]),
                        f"{int(counts.iloc[-1]):,} listings"
                    ),
                    (
                        "AREA GROUPS",
                        f"{filtered[borough_col].nunique(dropna=True):,}",
                        "Distinct area labels"
                    ),
                ])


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
                    map_df = map_df.sample(12000, random_state=42)

                hover_cols = [
                    c for c in [
                        room_col,
                        borough_col,
                        hood_col,
                        price_col,
                        reviews_col
                    ]
                    if c and c in map_df.columns
                ]

                fig = px.scatter_map(
                    map_df,
                    lat=lat_col,
                    lon=lon_col,
                    color=room_col if room_col else borough_col,
                    hover_data=hover_cols,
                    zoom=9,
                    map_style="carto-positron",
                    title="Geographic distribution of Airbnb listings",
                    color_discrete_sequence=PALETTE
                )

                fig.update_layout(
                    height=520,
                    margin=dict(l=3, r=3, t=50, b=3)
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                    config={
                        "displaylogo": False,
                        "scrollZoom": True
                    },
                    key="location_map"
                )

                st.caption(
                    f"Showing {len(map_df):,} valid coordinate points "
                    "(maximum 12,000 for browser performance)."
                )

            else:

                empty_state(
                    "No valid latitude/longitude pairs remain after filters."
                )

        else:

            empty_state(
                "The map requires both latitude and longitude columns."
            )


        c1, c2 = st.columns(2)

        with c1:

            if hood_col:

                counts = (
                    filtered[hood_col]
                    .fillna("Unknown")
                    .value_counts()
                    .head(10)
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
                    title="Top 10 neighbourhoods by listings",
                    color="Listings",
                    color_continuous_scale="Tealgrn"
                )

                show_chart(
                    fig, theme, PALETTE, 430, "location_top10"
                )


                neighbourhood_counts = (
                    filtered[hood_col]
                    .dropna()
                    .value_counts()
                )

                if not neighbourhood_counts.empty:

                    top_bottom = pd.concat([
                        neighbourhood_counts.head(5)
                        .rename("Listings")
                        .reset_index()
                        .assign(Rank="Most represented"),

                        neighbourhood_counts.tail(5)
                        .sort_values()
                        .rename("Listings")
                        .reset_index()
                        .assign(Rank="Least represented"),

                    ], ignore_index=True)

                    top_bottom = top_bottom.rename(
                        columns={
                            top_bottom.columns[0]: "Neighbourhood"
                        }
                    )

                    st.markdown(
                        "#### Most and least represented neighbourhoods"
                    )

                    st.dataframe(
                        top_bottom,
                        width="stretch",
                        hide_index=True
                    )

            else:

                empty_state(
                    "Neighbourhood column is unavailable."
                )


        with c2:

            if borough_col:

                counts = (
                    filtered[borough_col]
                    .fillna("Unknown")
                    .value_counts()
                    .rename_axis("Neighbourhood group")
                    .reset_index(name="Listings")
                )

                fig = px.pie(
                    counts,
                    names="Neighbourhood group",
                    values="Listings",
                    hole=.56,
                    title="Listing share by neighbourhood group",
                    color_discrete_sequence=PALETTE
                )

                show_chart(
                    fig, theme, PALETTE, 430, "location_pie"
                )

            else:

                empty_state(
                    "Neighbourhood group column is unavailable."
                )


        if borough_col and room_col:

            cross = (
                filtered.groupby([borough_col, room_col])
                .size()
                .reset_index(name="Listings")
            )

            fig = px.bar(
                cross,
                x=borough_col,
                y="Listings",
                color=room_col,
                barmode="stack",
                title="Room type distribution by neighbourhood group",
                color_discrete_sequence=PALETTE
            )

            show_chart(
                fig, theme, PALETTE, 410, "location_stacked"
            )


    # --------------------------------------------------------
    # 3. PRICING
    # --------------------------------------------------------

    elif selected_page == "Pricing Analysis":

        page_heading(
            "Pricing Analysis",
            "Nightly price distribution and comparisons across property types and locations."
        )

        if price_col and filtered[price_col].notna().any():

            p = filtered[price_col].dropna()

            q1 = p.quantile(.25)
            median = p.median()
            q3 = p.quantile(.75)

            metric_row([
                (
                    "AVERAGE PRICE",
                    money(p.mean()),
                    "Mean nightly price"
                ),
                (
                    "MEDIAN PRICE",
                    money(median),
                    "Median nightly price"
                ),
                (
                    "MINIMUM PRICE",
                    money(p.min()),
                    "Lowest valid price"
                ),
                (
                    "MAXIMUM PRICE",
                    money(p.max()),
                    "Highest valid price"
                ),
            ])


            c1, c2 = st.columns(2)

            with c1:

                fig = px.histogram(
                    filtered.dropna(subset=[price_col]),
                    x=price_col,
                    nbins=50,
                    marginal="box",
                    title="Nightly price distribution",
                    color_discrete_sequence=[ACCENTS["Emerald"]]
                )

                fig.update_xaxes(
                    title="Nightly price (USD)"
                )

                show_chart(
                    fig, theme, PALETTE, 400, "pricing_hist"
                )


            with c2:

                if room_col:

                    fig = px.box(
                        filtered.dropna(subset=[price_col]),
                        x=room_col,
                        y=price_col,
                        color=room_col,
                        points="outliers",
                        title="Price distribution by room type",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 400, "pricing_box"
                    )

                else:

                    empty_state(
                        "Room type column is unavailable."
                    )


            area_col = hood_col or borough_col

            if area_col:

                avg = (
                    group_mean(
                        filtered,
                        area_col,
                        price_col,
                        "Average price"
                    )
                    .head(15)
                    .sort_values("Average price")
                )

                fig = px.bar(
                    avg,
                    x="Average price",
                    y=area_col,
                    orientation="h",
                    title="Average price by neighbourhood (top 15)",
                    color="Average price",
                    color_continuous_scale="Sunset"
                )

                show_chart(
                    fig, theme, PALETTE, 430, "pricing_area"
                )


            if room_col:

                avg = group_mean(
                    filtered,
                    room_col,
                    price_col,
                    "Average price"
                )

                fig = px.bar(
                    avg,
                    x=room_col,
                    y="Average price",
                    color=room_col,
                    title="Average price by property type",
                    color_discrete_sequence=PALETTE
                )

                show_chart(
                    fig, theme, PALETTE, 370, "pricing_room"
                )


            if area_col:

                area_table = group_mean(
                    filtered,
                    area_col,
                    price_col,
                    "Average nightly price"
                )

                if not area_table.empty:

                    st.markdown(
                        "#### Highest and lowest average-priced neighbourhoods"
                    )

                    st.dataframe(
                        pd.concat([
                            area_table.head(5),
                            area_table.tail(5)
                        ]).drop_duplicates(),
                        width="stretch",
                        hide_index=True
                    )


            if reviews_col:

                tmp = filtered[
                    [price_col, reviews_col]
                ].dropna()

                if len(tmp) > 6000:
                    tmp = tmp.sample(6000, random_state=7)

                fig = px.scatter(
                    tmp,
                    x=price_col,
                    y=reviews_col,
                    opacity=.55,
                    render_mode="webgl",
                    title="Nightly price vs review count",
                    labels={
                        price_col: "Price (USD)",
                        reviews_col: "Number of reviews"
                    },
                    color_discrete_sequence=[ACCENTS["Coral"]]
                )

                show_chart(
                    fig, theme, PALETTE, 380, "pricing_scatter"
                )


            st.caption(
                f"Middle 50% of observed prices: {money(q1)} to {money(q3)}. "
                "These are listing prices, not realised revenue."
            )

        else:

            empty_state(
                "No valid numeric price values were found."
            )


    # --------------------------------------------------------
    # 4. ROOM TYPE
    # --------------------------------------------------------

    elif selected_page == "Room Type & Property Analysis":

        page_heading(
            "Room Type & Property Analysis",
            "Property mix and differences in price, reviews and availability by room type."
        )

        if room_col:

            counts = filtered[room_col].fillna("Unknown").value_counts()

            if not counts.empty:

                metric_row([
                    (
                        "MOST COMMON TYPE",
                        str(counts.index[0]),
                        f"{int(counts.iloc[0]):,} listings"
                    ),
                    (
                        "ROOM TYPES",
                        f"{filtered[room_col].nunique(dropna=True):,}",
                        "Distinct room type labels"
                    ),
                    (
                        "TOP TYPE SHARE",
                        f"{counts.iloc[0] / max(counts.sum(), 1) * 100:.1f}%",
                        "Share of classified listings"
                    ),
                ])


            c1, c2 = st.columns(2)

            with c1:

                mix = (
                    counts
                    .rename_axis("Room type")
                    .reset_index(name="Listings")
                )

                fig = px.pie(
                    mix,
                    names="Room type",
                    values="Listings",
                    hole=.6,
                    title="Room type composition",
                    color_discrete_sequence=PALETTE
                )

                show_chart(
                    fig, theme, PALETTE, 390, "room_mix"
                )


            with c2:

                if price_col:

                    avg = group_mean(
                        filtered,
                        room_col,
                        price_col,
                        "Average price"
                    )

                    fig = px.bar(
                        avg,
                        x=room_col,
                        y="Average price",
                        color=room_col,
                        title="Average nightly price by room type",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 390, "room_price"
                    )

                else:

                    empty_state(
                        "Price column is unavailable."
                    )


            c1, c2 = st.columns(2)

            with c1:

                if borough_col:

                    cross = (
                        filtered.groupby([borough_col, room_col])
                        .size()
                        .reset_index(name="Listings")
                    )

                    fig = px.bar(
                        cross,
                        x=borough_col,
                        y="Listings",
                        color=room_col,
                        barmode="stack",
                        title="Room type by neighbourhood group",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 400, "room_by_area"
                    )

                else:

                    empty_state(
                        "Neighbourhood group is unavailable."
                    )


            with c2:

                if reviews_col:

                    avg = group_mean(
                        filtered,
                        room_col,
                        reviews_col,
                        "Average reviews"
                    )

                    fig = px.bar(
                        avg,
                        x=room_col,
                        y="Average reviews",
                        color=room_col,
                        title="Average reviews by room type",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 400, "room_reviews"
                    )

                else:

                    empty_state(
                        "Review count is unavailable."
                    )


            if avail_col:

                valid = filtered[
                    filtered[avail_col].between(0, 365)
                ]

                avg = group_mean(
                    valid,
                    room_col,
                    avail_col,
                    "Average available days"
                )

                if not avg.empty:

                    fig = px.bar(
                        avg,
                        x=room_col,
                        y="Average available days",
                        color=room_col,
                        title="Availability by room type",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 370, "room_availability"
                    )

        else:

            empty_state(
                "Room type/property column was not detected."
            )


    # --------------------------------------------------------
    # 5. HOST ANALYSIS
    # --------------------------------------------------------

    elif selected_page == "Host Analysis":

        page_heading(
            "Host Analysis",
            "Host portfolio, verification and listing-level outcomes. "
            "Host IDs are not exposed in public-facing charts."
        )

        if host_id_col:

            agg = {
                "Listings": (host_id_col, "size")
            }

            if price_col:
                agg["Average price"] = (price_col, "mean")

            if reviews_col:
                agg["Total reviews"] = (reviews_col, "sum")

            if rating_col:
                agg["Average rating"] = (rating_col, "mean")


            host = (
                filtered.groupby(host_id_col, dropna=False)
                .agg(**agg)
                .reset_index()
                .sort_values("Listings", ascending=False)
            )

            metric_row([
                (
                    "TOTAL HOSTS",
                    f"{filtered[host_id_col].nunique():,}",
                    "Distinct host identifiers"
                ),
                (
                    "MULTI-LISTING HOSTS",
                    f"{int((host['Listings'] > 1).sum()):,}",
                    "Hosts with more than one filtered listing"
                ),
                (
                    "LARGEST PORTFOLIO",
                    f"{int(host['Listings'].max()):,}"
                    if not host.empty else "—",
                    "Listings attributed to one host"
                ),
            ])


            top = host.head(15).copy()

            top["Host label"] = [
                f"Host {i+1}"
                for i in range(len(top))
            ]

            fig = px.bar(
                top,
                x="Listings",
                y="Host label",
                orientation="h",
                title="Top 15 hosts by listing count",
                color="Listings",
                color_continuous_scale="Tealgrn"
            )

            fig.update_layout(
                yaxis={"categoryorder": "total ascending"}
            )

            show_chart(
                fig, theme, PALETTE, 450, "host_top"
            )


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
                        hole=.58,
                        title="Verified and unverified listing labels",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 360, "host_verified_pie"
                    )


                with c2:

                    if price_col:

                        avg = group_mean(
                            filtered,
                            verified_col,
                            price_col,
                            "Average price"
                        )

                        fig = px.bar(
                            avg,
                            x=verified_col,
                            y="Average price",
                            color=verified_col,
                            title="Average price by host verification",
                            color_discrete_sequence=PALETTE
                        )

                        show_chart(
                            fig, theme, PALETTE, 350,
                            "host_verified_price"
                        )

                    else:

                        empty_state(
                            "Price column unavailable."
                        )


                if rating_col:

                    avg = group_mean(
                        filtered,
                        verified_col,
                        rating_col,
                        "Average rating"
                    )

                    fig = px.bar(
                        avg,
                        x=verified_col,
                        y="Average rating",
                        color=verified_col,
                        title="Average rating by verification status",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 350,
                        "host_verified_rating"
                    )


            if reviews_col:

                host_reviews = (
                    filtered.groupby(host_id_col)[reviews_col]
                    .sum()
                    .sort_values(ascending=False)
                    .head(15)
                    .reset_index(name="Total reviews")
                )

                host_reviews["Host label"] = [
                    f"Host {i+1}"
                    for i in range(len(host_reviews))
                ]

                fig = px.bar(
                    host_reviews,
                    x="Total reviews",
                    y="Host label",
                    orientation="h",
                    title="Top hosts by combined listing reviews",
                    color="Total reviews",
                    color_continuous_scale="Sunset"
                )

                show_chart(
                    fig, theme, PALETTE, 420, "host_reviews"
                )


            if COL.get("host_listing_count") and rating_col:

                hcount = COL["host_listing_count"]

                tmp = filtered[
                    [hcount, rating_col]
                ].dropna()

                fig = px.scatter(
                    tmp,
                    x=hcount,
                    y=rating_col,
                    opacity=.5,
                    title="Host listing count vs listing rating",
                    color_discrete_sequence=[ACCENTS["Coral"]]
                )

                show_chart(
                    fig, theme, PALETTE, 370,
                    "host_count_rating"
                )


            st.caption(
                "These are listing-level statistics, not host earnings, "
                "causal performance or occupancy."
            )

        else:

            empty_state(
                "Host analysis requires a host ID column."
            )


    # --------------------------------------------------------
    # 6. CUSTOMER PREFERENCES
    # --------------------------------------------------------

    elif selected_page == "Customer Preferences":

        page_heading(
            "Customer Preferences",
            "Guest-facing listing and review signals, used only as proxies."
        )

        st.info(
            "The dataset does not contain confirmed booking transactions. "
            "Reviews and listing settings are not booking counts, unique guest "
            "counts or occupancy."
        )

        c1, c2 = st.columns(2)

        with c1:

            if room_col:

                counts = (
                    filtered[room_col]
                    .fillna("Unknown")
                    .value_counts()
                    .rename_axis("Room type")
                    .reset_index(name="Listings")
                )

                fig = px.pie(
                    counts,
                    names="Room type",
                    values="Listings",
                    hole=.58,
                    title="Most common room types",
                    color_discrete_sequence=PALETTE
                )

                show_chart(
                    fig, theme, PALETTE, 390, "pref_room"
                )

            else:

                empty_state(
                    "Room type field unavailable."
                )


        with c2:

            instant = COL.get("instant_bookable")

            if instant:

                counts = (
                    filtered[instant]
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
                    hole=.58,
                    title="Instant-bookable listing share",
                    color_discrete_sequence=PALETTE
                )

                show_chart(
                    fig, theme, PALETTE, 390, "pref_instant"
                )

            else:

                empty_state(
                    "Instant-booking field unavailable."
                )


        c1, c2 = st.columns(2)

        with c1:

            cancel = COL.get("cancellation_policy")

            if cancel:

                counts = (
                    filtered[cancel]
                    .fillna("Unknown")
                    .value_counts()
                    .rename_axis("Cancellation policy")
                    .reset_index(name="Listings")
                )

                fig = px.bar(
                    counts,
                    x="Cancellation policy",
                    y="Listings",
                    color="Cancellation policy",
                    title="Cancellation policy distribution",
                    color_discrete_sequence=PALETTE
                )

                show_chart(
                    fig, theme, PALETTE, 390, "pref_cancel"
                )

            else:

                empty_state(
                    "Cancellation policy field unavailable."
                )


        with c2:

            if hood_col and reviews_col:

                top = (
                    filtered.dropna(
                        subset=[hood_col, reviews_col]
                    )
                    .groupby(hood_col)[reviews_col]
                    .sum()
                    .nlargest(10)
                    .sort_values()
                    .reset_index(name="Total reviews")
                )

                fig = px.bar(
                    top,
                    x="Total reviews",
                    y=hood_col,
                    orientation="h",
                    title="Most reviewed neighbourhoods (review proxy)",
                    color="Total reviews",
                    color_continuous_scale="Tealgrn"
                )

                show_chart(
                    fig, theme, PALETTE, 390,
                    "pref_neighbourhood_reviews"
                )

            else:

                empty_state(
                    "Neighbourhood and review fields are needed."
                )


        if room_col and reviews_col:

            avg = group_mean(
                filtered,
                room_col,
                reviews_col,
                "Average listing reviews"
            )

            fig = px.bar(
                avg,
                x=room_col,
                y="Average listing reviews",
                color=room_col,
                title="Average reviews by room type",
                color_discrete_sequence=PALETTE
            )

            show_chart(
                fig, theme, PALETTE, 370,
                "pref_room_reviews"
            )


    # --------------------------------------------------------
    # 7. REVIEWS & RATINGS
    # --------------------------------------------------------

    elif selected_page == "Reviews & Ratings Analysis":

        page_heading(
            "Reviews & Ratings Analysis",
            "Rating distribution, review volume and listing-level relationships."
        )

        if reviews_col:

            cards = [
                (
                    "TOTAL REVIEWS",
                    fmt(filtered[reviews_col].sum(min_count=1)),
                    "Sum of listing review counts"
                ),
                (
                    "AVG. REVIEWS",
                    fmt(filtered[reviews_col].mean(), 1),
                    "Mean reviews per listing"
                ),
                (
                    "LISTINGS WITH REVIEWS",
                    f"{int((filtered[reviews_col] > 0).sum()):,}",
                    "Listings with one or more reviews"
                ),
            ]

            if rating_col:

                cards.append((
                    "AVERAGE RATING",
                    f"{filtered[rating_col].mean():.2f}/5"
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
                    title="Review count distribution",
                    color_discrete_sequence=[ACCENTS["Teal"]]
                )

                show_chart(
                    fig, theme, PALETTE, 380, "review_hist"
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
                        color_continuous_scale="Viridis"
                    )

                    show_chart(
                        fig, theme, PALETTE, 380, "review_rating"
                    )

                else:

                    empty_state(
                        "Rating field unavailable."
                    )


            if hood_col and rating_col:

                rated = (
                    filtered.dropna(
                        subset=[hood_col, rating_col]
                    )
                    .groupby(hood_col)[rating_col]
                    .agg(
                        Average="mean",
                        Listings="count"
                    )
                    .reset_index()
                )

                ranked = (
                    rated[rated["Listings"] >= 10]
                    .sort_values("Average", ascending=False)
                )

                if not ranked.empty:

                    c1, c2 = st.columns(2)

                    with c1:

                        top = ranked.head(10).sort_values("Average")

                        fig = px.bar(
                            top,
                            x="Average",
                            y=hood_col,
                            orientation="h",
                            title="Highest-rated neighbourhoods (10+ ratings)",
                            color="Average",
                            color_continuous_scale="Tealgrn"
                        )

                        show_chart(
                            fig, theme, PALETTE, 430,
                            "review_high_hood"
                        )


                    with c2:

                        low = ranked.tail(10).sort_values(
                            "Average",
                            ascending=False
                        )

                        fig = px.bar(
                            low,
                            x="Average",
                            y=hood_col,
                            orientation="h",
                            title="Lowest-rated neighbourhoods (10+ ratings)",
                            color="Average",
                            color_continuous_scale="Sunset"
                        )

                        show_chart(
                            fig, theme, PALETTE, 430,
                            "review_low_hood"
                        )


            if last_review_col:

                dates = filtered.dropna(
                    subset=[last_review_col]
                ).copy()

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
                        .reset_index(
                            name="Listings with last review"
                        )
                    )

                    fig = px.line(
                        trend,
                        x="Review month",
                        y="Listings with last review",
                        markers=True,
                        title="Listings by last-review month",
                        color_discrete_sequence=[ACCENTS["Emerald"]]
                    )

                    show_chart(
                        fig, theme, PALETTE, 380,
                        "review_timeline"
                    )


            if price_col and rating_col:

                tmp = filtered[
                    [price_col, rating_col]
                ].dropna()

                if len(tmp) > 6000:
                    tmp = tmp.sample(6000, random_state=42)

                fig = px.scatter(
                    tmp,
                    x=price_col,
                    y=rating_col,
                    opacity=.5,
                    render_mode="webgl",
                    title="Nightly price vs rating",
                    color_discrete_sequence=[ACCENTS["Coral"]]
                )

                show_chart(
                    fig, theme, PALETTE, 370,
                    "review_price_rating"
                )


            if avail_col:

                tmp = filtered[
                    [avail_col, reviews_col]
                ].dropna()

                tmp = tmp[
                    tmp[avail_col].between(0, 365)
                ]

                if len(tmp) > 6000:
                    tmp = tmp.sample(6000, random_state=42)

                if not tmp.empty:

                    fig = px.scatter(
                        tmp,
                        x=avail_col,
                        y=reviews_col,
                        opacity=.5,
                        render_mode="webgl",
                        title="Availability vs listing reviews",
                        labels={
                            avail_col: "Available days (0–365)",
                            reviews_col: "Number of reviews"
                        },
                        color_discrete_sequence=[ACCENTS["Teal"]]
                    )

                    show_chart(
                        fig, theme, PALETTE, 370,
                        "review_availability"
                    )


            name_col = COL.get("listing_name")

            if name_col:

                top = (
                    filtered.dropna(subset=[reviews_col])
                    .nlargest(10, reviews_col)
                )

                fields = [
                    c for c in [
                        name_col,
                        borough_col,
                        hood_col,
                        room_col,
                        reviews_col,
                        rating_col
                    ]
                    if c and c in top.columns
                ]

                if fields:

                    st.markdown(
                        "#### Listings with the highest review counts"
                    )

                    st.dataframe(
                        top[fields],
                        width="stretch",
                        hide_index=True
                    )

        else:

            empty_state(
                "Review analysis requires a number-of-reviews field."
            )


    # --------------------------------------------------------
    # 8. AVAILABILITY
    # --------------------------------------------------------

    elif selected_page == "Availability Analysis":

        page_heading(
            "Availability Analysis",
            "Calendar availability and minimum stay settings. Availability is not occupancy."
        )

        if avail_col:

            values = filtered[avail_col].dropna()
            valid = values[values.between(0, 365)]

            metric_row([
                (
                    "AVG. AVAILABLE DAYS",
                    fmt(valid.mean()),
                    "Mean of values from 0 to 365"
                ),
                (
                    "ZERO AVAILABLE DAYS",
                    f"{int((valid == 0).sum()):,}",
                    "Listings with zero available days"
                ),
                (
                    "365 AVAILABLE DAYS",
                    f"{int((valid == 365).sum()):,}",
                    "Listings with 365 available days"
                ),
                (
                    "INVALID RANGE VALUES",
                    f"{int((~values.between(0, 365)).sum()):,}",
                    "Values outside 0–365"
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
                        title="Availability distribution",
                        color_discrete_sequence=[ACCENTS["Emerald"]]
                    )

                    show_chart(
                        fig, theme, PALETTE, 390,
                        "avail_hist"
                    )

                else:

                    empty_state(
                        "No valid availability values."
                    )


            with c2:

                if room_col:

                    avg = group_mean(
                        filtered[
                            filtered[avail_col].between(0, 365)
                        ],
                        room_col,
                        avail_col,
                        "Average available days"
                    )

                    if not avg.empty:

                        fig = px.bar(
                            avg,
                            x=room_col,
                            y="Average available days",
                            color=room_col,
                            title="Availability by room type",
                            color_discrete_sequence=PALETTE
                        )

                        show_chart(
                            fig, theme, PALETTE, 390,
                            "avail_room"
                        )

                else:

                    empty_state(
                        "Room type field unavailable."
                    )


            if borough_col:

                avg = group_mean(
                    filtered[
                        filtered[avail_col].between(0, 365)
                    ],
                    borough_col,
                    avail_col,
                    "Average available days"
                )

                if not avg.empty:

                    fig = px.bar(
                        avg,
                        x=borough_col,
                        y="Average available days",
                        color=borough_col,
                        title="Availability by neighbourhood group",
                        color_discrete_sequence=PALETTE
                    )

                    show_chart(
                        fig, theme, PALETTE, 380,
                        "avail_area"
                    )


            if min_nights_col:

                mins = filtered[min_nights_col].dropna()
                mins = mins[mins >= 0]

                if not mins.empty:

                    upper = mins.quantile(.99)

                    fig = px.histogram(
                        pd.DataFrame({
                            "Minimum nights": mins[mins <= upper]
                        }),
                        x="Minimum nights",
                        nbins=40,
                        title="Minimum-night requirements (up to 99th percentile)",
                        color_discrete_sequence=[ACCENTS["Gold"]]
                    )

                    show_chart(
                        fig, theme, PALETTE, 360,
                        "avail_min_nights"
                    )


            valid_rows = filtered.dropna(
                subset=[avail_col]
            ).copy()

            valid_rows = valid_rows[
                valid_rows[avail_col].between(0, 365)
            ]

            if not valid_rows.empty:

                fields = [
                    c for c in [
                        COL.get("listing_name"),
                        borough_col,
                        hood_col,
                        room_col,
                        avail_col
                    ]
                    if c and c in valid_rows.columns
                ]

                high = valid_rows.nlargest(
                    8,
                    avail_col
                )[fields].copy()

                high.insert(
                    0,
                    "Availability group",
                    "Most available"
                )

                low = valid_rows.nsmallest(
                    8,
                    avail_col
                )[fields].copy()

                low.insert(
                    0,
                    "Availability group",
                    "Least available"
                )

                st.markdown(
                    "#### Most and least available listings"
                )

                st.dataframe(
                    pd.concat([high, low], ignore_index=True),
                    width="stretch",
                    hide_index=True
                )


            st.warning(
                "Listed availability is not actual occupancy or confirmed bookings."
            )

        else:

            empty_state(
                "Availability field was not detected."
            )


    # --------------------------------------------------------
    # 9. OUTLIERS
    # --------------------------------------------------------

    elif selected_page == "Outliers & Anomaly Detection":

        page_heading(
            "Outliers & Anomaly Detection",
            "IQR screening of numerical fields. Original data is not changed."
        )

        candidates = [
            COL.get(x)
            for x in [
                "price",
                "minimum_nights",
                "reviews",
                "reviews_per_month",
                "availability",
                "service_fee",
                "rating"
            ]
        ]

        candidates = [
            c for c in candidates
            if c and c in filtered.columns
        ]

        report, flags = build_outlier_report(
            filtered,
            candidates
        )

        flagged = int(flags.sum()) if len(flags) else 0

        metric_row([
            (
                "FIELDS CHECKED",
                f"{len(report):,}",
                "Numeric fields with sufficient observations"
            ),
            (
                "ROWS FLAGGED",
                f"{flagged:,}",
                "Rows with one or more IQR flags"
            ),
            (
                "FLAGGED ROW SHARE",
                f"{flagged / max(len(filtered), 1) * 100:.2f}%",
                "Share of filtered records"
            ),
        ])


        if not report.empty:

            st.markdown("#### Outlier summary")

            st.dataframe(
                report.round(2),
                width="stretch",
                hide_index=True
            )

            c1, c2 = st.columns(2)

            with c1:

                fig = px.bar(
                    report.sort_values("Outlier count"),
                    x="Outlier count",
                    y="Column",
                    orientation="h",
                    title="Outliers by numerical field",
                    color="Outlier count",
                    color_continuous_scale="Sunset"
                )

                show_chart(
                    fig, theme, PALETTE, 420,
                    "outlier_counts"
                )


            with c2:

                choices = [
                    c for c in candidates
                    if filtered[c].notna().any()
                ]

                if choices:

                    selected_numeric = st.selectbox(
                        "Box plot field",
                        choices,
                        key="outlier_box_column"
                    )

                    fig = px.box(
                        filtered.dropna(
                            subset=[selected_numeric]
                        ),
                        y=selected_numeric,
                        points="outliers",
                        title=f"Outlier view: {selected_numeric}",
                        color_discrete_sequence=[ACCENTS["Coral"]]
                    )

                    show_chart(
                        fig, theme, PALETTE, 420,
                        "outlier_box"
                    )


            outlier_rows = filtered.loc[flags].copy()

            display_fields = [
                c for c in [
                    COL.get("listing_name"),
                    borough_col,
                    hood_col,
                    room_col,
                    price_col,
                    min_nights_col,
                    reviews_col,
                    avail_col
                ]
                if c and c in outlier_rows.columns
            ]

            st.markdown("#### Flagged records")

            st.caption(
                f"Showing up to 500 of {len(outlier_rows):,} flagged records."
            )

            st.dataframe(
                outlier_rows[display_fields].head(500)
                if display_fields
                else outlier_rows.head(500),
                width="stretch",
                height=400,
                hide_index=True
            )

            download_frame(
                "⬇️ Download flagged records",
                outlier_rows[display_fields]
                if display_fields
                else outlier_rows,
                "airbnb_outlier_records.csv",
                "outlier_download"
            )

        else:

            empty_state(
                "Not enough numeric data to run IQR detection."
            )


    # --------------------------------------------------------
    # 10. DATA EXPLORER
    # --------------------------------------------------------

    elif selected_page == "Data Explorer":

        page_heading(
            "Data Explorer",
            "Preview, search, inspect and export the uploaded Airbnb records."
        )

        st.markdown("#### Original dataset preview")

        st.dataframe(
            source.head(20),
            width="stretch",
            height=300,
            hide_index=True
        )


        search = st.text_input(
            "Search text fields",
            placeholder="Neighbourhood, host name, room type, policy…",
            key="explorer_search"
        )

        view = filtered.copy()

        if search.strip():

            text_cols = view.select_dtypes(
                include=["object", "string"]
            ).columns.tolist()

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
            key="explorer_size"
        )

        total_pages = max(
            1,
            int(np.ceil(len(view) / page_size))
        )

        page_num = st.number_input(
            "Page",
            min_value=1,
            max_value=total_pages,
            value=1,
            step=1,
            key="explorer_page"
        )

        start = (
            int(page_num) - 1
        ) * int(page_size)

        st.caption(
            f"{len(view):,} matching records · "
            f"page {int(page_num)} of {total_pages}"
        )

        st.dataframe(
            view.iloc[start:start + int(page_size)],
            width="stretch",
            height=440,
            hide_index=True
        )


        c1, c2 = st.columns(2)

        with c1:

            st.markdown("**Numerical summary**")

            st.dataframe(
                filtered.describe(include=[np.number]).T,
                width="stretch"
            )

        with c2:

            st.markdown("**Categorical summary**")

            st.dataframe(
                filtered.describe(include=["object", "string"]).T,
                width="stretch"
            )


        schema = pd.DataFrame({
            "Column": df.columns,
            "Data type": [
                str(df[c].dtype)
                for c in df.columns
            ],
            "Non-null": [
                int(df[c].notna().sum())
                for c in df.columns
            ],
            "Unique": [
                int(df[c].nunique(dropna=True))
                for c in df.columns
            ],
        })

        st.markdown("#### Column schema")

        st.dataframe(
            schema,
            width="stretch",
            hide_index=True
        )


    # --------------------------------------------------------
    # 11. DATA CLEANING & QUALITY
    # --------------------------------------------------------

    elif selected_page == "Data Cleaning & Quality":

        page_heading(
            "Data Cleaning & Quality",
            "Inspect source quality and choose operations for a separate cleaned copy."
        )

        missing = (
            source.isna()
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
            / max(len(source), 1)
            * 100
        ).round(2)

        duplicate_count = int(source.duplicated().sum())
        missing_total = int(source.isna().sum().sum())

        metric_row([
            (
                "SOURCE ROWS",
                f"{len(source):,}",
                "Uploaded rows"
            ),
            (
                "SOURCE COLUMNS",
                f"{source.shape[1]:,}",
                "Uploaded columns"
            ),
            (
                "DUPLICATES",
                f"{duplicate_count:,}",
                "Exact duplicate records"
            ),
            (
                "MISSING CELLS",
                f"{missing_total:,}",
                "Missing source values"
            ),
        ])


        st.markdown("#### Choose cleaning operations")

        c1, c2 = st.columns(2)

        with c1:

            remove_dups = st.checkbox(
                "Remove exact duplicate rows",
                value=True,
                key="clean_dups"
            )

            fix_locations = st.checkbox(
                "Correct known neighbourhood spelling variants",
                value=True,
                key="clean_locations"
            )

        with c2:

            fill_categories = st.checkbox(
                "Label selected missing categories as Unknown",
                value=False,
                key="clean_categories"
            )

            invalidate_bad = st.checkbox(
                "Set invalid availability, ratings and minimum nights to missing",
                value=True,
                key="clean_invalid"
            )


        cleaned = build_cleaned(
            df,
            remove_dups,
            fix_locations,
            fill_categories,
            invalidate_bad
        )

        st.success(
            f"Separate cleaned copy prepared: {len(cleaned):,} rows × "
            f"{cleaned.shape[1]} columns. Original source remains unchanged."
        )


        c1, c2 = st.columns(2)

        with c1:

            fig = px.bar(
                missing.sort_values("Missing %").tail(18),
                x="Missing %",
                y="Column",
                orientation="h",
                title="Columns with highest missing percentages",
                color="Missing %",
                color_continuous_scale="Reds"
            )

            show_chart(
                fig, theme, PALETTE, 470,
                "quality_missing"
            )


        with c2:

            numeric = df.select_dtypes(
                include=np.number
            ).copy()

            for identifier in [
                COL.get("listing_id"),
                COL.get("host_id")
            ]:

                if identifier and identifier in numeric.columns:
                    numeric = numeric.drop(columns=[identifier])

            if numeric.shape[1] >= 2:

                fig = px.imshow(
                    numeric.corr(),
                    text_auto=".2f",
                    aspect="auto",
                    title="Numeric correlation heatmap",
                    color_continuous_scale="RdBu",
                    zmin=-1,
                    zmax=1
                )

                show_chart(
                    fig, theme, PALETTE, 470,
                    "quality_correlation"
                )

            else:

                empty_state(
                    "At least two numerical measures are needed for correlation."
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


        source_to_target = {}

        for role, aliases in ALIASES.items():

            for alias in aliases:

                source_to_target[norm_col(alias)] = role


        type_rows = []

        for original_col in source.columns:

            normalized = norm_col(original_col)

            analysis_name = source_to_target.get(
                normalized,
                normalized
            )

            type_rows.append({
                "Original column": str(original_col),
                "Source type": str(source[original_col].dtype),
                "Analysis column": analysis_name,
                "Analysis type": (
                    str(df[analysis_name].dtype)
                    if analysis_name in df.columns
                    else "Not mapped"
                ),
            })


        st.markdown("#### Data type inspection")

        st.dataframe(
            pd.DataFrame(type_rows),
            width="stretch",
            hide_index=True
        )


        st.markdown("#### Cleaned dataset preview")

        st.dataframe(
            cleaned.head(30),
            width="stretch",
            height=340,
            hide_index=True
        )

        download_frame(
            "⬇️ Download cleaned dataset",
            cleaned,
            "airbnb_cleaned_dataset.csv",
            "cleaning_download"
        )

        download_frame(
            "⬇️ Download missing-value report",
            missing,
            "airbnb_missing_values_report.csv",
            "cleaning_missing_download"
        )


    # --------------------------------------------------------
    # 12. INSIGHTS & RECOMMENDATIONS
    # --------------------------------------------------------

    elif selected_page == "Insights & Recommendations":

        page_heading(
            "Insights & Recommendations",
            "Evidence-based findings from the current filtered dataset."
        )

        insights = []


        if borough_col:

            counts = filtered[borough_col].dropna().value_counts()

            if not counts.empty:

                insights.append((
                    "Top listing group",
                    f"{counts.index[0]} has {int(counts.iloc[0]):,} listings."
                ))


        if room_col:

            counts = filtered[room_col].dropna().value_counts()

            if not counts.empty:

                insights.append((
                    "Most common room type",
                    f"{counts.index[0]} has {int(counts.iloc[0]):,} listings."
                ))


        area_col = hood_col or borough_col

        if area_col and price_col:

            avg = group_mean(
                filtered,
                area_col,
                price_col,
                "Average price"
            )

            if len(avg) >= 2:

                insights.append((
                    "Highest-priced area",
                    f"{avg.iloc[0][area_col]} averages "
                    f"{money(avg.iloc[0]['Average price'])} per night."
                ))

                insights.append((
                    "Lowest-priced area",
                    f"{avg.iloc[-1][area_col]} averages "
                    f"{money(avg.iloc[-1]['Average price'])} per night."
                ))


        if hood_col and reviews_col:

            totals = (
                filtered.dropna(
                    subset=[hood_col, reviews_col]
                )
                .groupby(hood_col)[reviews_col]
                .sum()
                .sort_values(ascending=False)
            )

            if not totals.empty:

                insights.append((
                    "Most reviewed neighbourhood",
                    f"{totals.index[0]} has "
                    f"{int(totals.iloc[0]):,} combined listing reviews."
                ))


        if room_col and rating_col:

            avg = group_mean(
                filtered,
                room_col,
                rating_col,
                "Average rating"
            )

            if not avg.empty:

                insights.append((
                    "Highest-rated property type",
                    f"{avg.iloc[0][room_col]} averages "
                    f"{avg.iloc[0]['Average rating']:.2f}/5."
                ))


        if verified_col:

            vals = (
                filtered[verified_col]
                .astype("string")
                .str.lower()
            )

            verified_count = int(
                vals.isin(["verified", "true", "yes", "1"]).sum()
            )

            labelled = int(vals.notna().sum())

            if labelled:

                insights.append((
                    "Host verification",
                    f"{verified_count:,} of {labelled:,} labelled listings "
                    f"are marked verified "
                    f"({verified_count / labelled * 100:.1f}%)."
                ))


        if price_col and filtered[price_col].notna().any():

            p = filtered[price_col].dropna()

            q1 = p.quantile(.25)
            q3 = p.quantile(.75)
            iqr = q3 - q1

            outliers = int(
                (
                    (p < q1 - 1.5 * iqr)
                    | (p > q3 + 1.5 * iqr)
                ).sum()
            )

            insights.append((
                "Pricing distribution",
                f"Median price is {money(p.median())}; "
                f"the middle 50% range is {money(q1)}–{money(q3)}."
            ))

            insights.append((
                "Potential price anomalies",
                f"IQR screening flags {outliers:,} values for review. "
                "These are not automatically errors."
            ))


        if avail_col:

            a = filtered[avail_col].dropna()
            a = a[a.between(0, 365)]

            if not a.empty:

                insights.append((
                    "Availability signal",
                    f"Average valid listed availability is "
                    f"{a.mean():.0f} days. This is not occupancy."
                ))


        if insights:

            for i in range(0, len(insights), 2):

                c1, c2 = st.columns(2)

                with c1:

                    with st.container(border=True):

                        st.markdown(
                            f"**✦ {insights[i][0]}**"
                        )

                        st.write(insights[i][1])


                if i + 1 < len(insights):

                    with c2:

                        with st.container(border=True):

                            st.markdown(
                                f"**✦ {insights[i+1][0]}**"
                            )

                            st.write(insights[i+1][1])

        else:

            empty_state(
                "Not enough compatible fields for calculated insights."
            )


        st.warning(
            "These are descriptive insights, not causal conclusions. "
            "The dataset has no confirmed booking transactions, actual occupancy "
            "or realised revenue."
        )


    # --------------------------------------------------------
    # 13. REPORTS & DOWNLOADS
    # --------------------------------------------------------

    elif selected_page == "Reports & Downloads":

        page_heading(
            "Reports & Downloads",
            "Export filtered listings, cleaned data and quality/analysis reports."
        )

        st.markdown("#### Dataset exports")

        c1, c2 = st.columns(2)

        with c1:

            download_frame(
                "⬇️ Download filtered dataset",
                filtered,
                "airbnb_filtered_dataset.csv",
                "report_filtered"
            )

        with c2:

            default_cleaned = build_cleaned(df)

            download_frame(
                "⬇️ Download cleaned dataset",
                default_cleaned,
                "airbnb_cleaned_dataset.csv",
                "report_cleaned"
            )


        missing = (
            source.isna()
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
            / max(len(source), 1)
            * 100
        ).round(2)


        st.markdown("#### Quality reports")

        c1, c2 = st.columns(2)

        with c1:

            download_frame(
                "⬇️ Download missing-value report",
                missing,
                "airbnb_missing_values_report.csv",
                "report_missing"
            )

        with c2:

            candidates = [
                COL.get(x)
                for x in [
                    "price",
                    "minimum_nights",
                    "reviews",
                    "reviews_per_month",
                    "availability",
                    "service_fee",
                    "rating"
                ]
            ]

            candidates = [
                c for c in candidates
                if c and c in filtered.columns
            ]

            outlier_report, outlier_flags = build_outlier_report(
                filtered,
                candidates
            )

            download_frame(
                "⬇️ Download outlier summary",
                outlier_report,
                "airbnb_outlier_summary.csv",
                "report_outliers"
            )


        outlier_records = filtered.loc[outlier_flags].copy()

        display_cols = [
            c for c in [
                COL.get("listing_name"),
                borough_col,
                hood_col,
                room_col,
                price_col,
                min_nights_col,
                reviews_col,
                avail_col
            ]
            if c and c in outlier_records.columns
        ]

        download_frame(
            "⬇️ Download flagged outlier records",
            outlier_records[display_cols]
            if display_cols
            else outlier_records,
            "airbnb_outlier_records.csv",
            "report_outlier_records"
        )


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
                "Metric": "Average reviews per listing",
                "Value": avg_reviews
            },
            {
                "Metric": "Average rating",
                "Value": avg_rating
            },
            {
                "Metric": "Source duplicate rows",
                "Value": int(source.duplicated().sum())
            },
        ])

        st.markdown("#### Analysis summary")

        st.dataframe(
            summary,
            width="stretch",
            hide_index=True
        )

        download_frame(
            "⬇️ Download analysis summary",
            summary,
            "airbnb_analysis_summary.csv",
            "report_summary"
        )


# ============================================================
# RIGHT-SIDE INSIGHTS PANEL: VISIBLE ON ALL 13 PAGES
# ============================================================

with insights_col:

    with st.container(border=True):

        st.markdown(
            '<div class="right-title">✨ Live Insights</div>',
            unsafe_allow_html=True
        )

        st.caption(
            f"Based on {len(filtered):,} filtered listings"
        )


        def insight_card(label, detail):

            st.markdown(
                '<div class="insight-box"><b>' +
                html.escape(str(label)) +
                '</b><span>' +
                html.escape(str(detail)) +
                '</span></div>',
                unsafe_allow_html=True
            )


        if borough_col:

            counts = filtered[borough_col].dropna().value_counts()

            if not counts.empty:

                share = (
                    counts.iloc[0]
                    / max(counts.sum(), 1)
                    * 100
                )

                insight_card(
                    "📍 Top neighbourhood group",
                    f"{counts.index[0]}: {int(counts.iloc[0]):,} listings "
                    f"({share:.1f}%)."
                )


        if hood_col:

            counts = filtered[hood_col].dropna().value_counts()

            if not counts.empty:

                insight_card(
                    "🏘️ Leading neighbourhood",
                    f"{counts.index[0]} has {int(counts.iloc[0]):,} listings."
                )


        if room_col:

            counts = filtered[room_col].dropna().value_counts()

            if not counts.empty:

                insight_card(
                    "🏠 Most common room type",
                    f"{counts.index[0]} appears in {int(counts.iloc[0]):,} listings."
                )


        area_col = hood_col or borough_col

        if area_col and price_col:

            avg = group_mean(
                filtered,
                area_col,
                price_col,
                "Average price"
            )

            if not avg.empty:

                insight_card(
                    "💰 Highest average price",
                    f"{avg.iloc[0][area_col]}: "
                    f"{money(avg.iloc[0]['Average price'])} per night."
                )


        if hood_col and reviews_col:

            rev = (
                filtered.dropna(
                    subset=[hood_col, reviews_col]
                )
                .groupby(hood_col)[reviews_col]
                .sum()
                .sort_values(ascending=False)
            )

            if not rev.empty:

                insight_card(
                    "⭐ Most reviewed neighbourhood",
                    f"{rev.index[0]} has {int(rev.iloc[0]):,} combined reviews."
                )


        if room_col and rating_col:

            rated = group_mean(
                filtered,
                room_col,
                rating_col,
                "Average rating"
            )

            if not rated.empty:

                insight_card(
                    "🏅 Highest-rated room type",
                    f"{rated.iloc[0][room_col]}: "
                    f"{rated.iloc[0]['Average rating']:.2f}/5."
                )


        if verified_col:

            vals = (
                filtered[verified_col]
                .astype("string")
                .str.lower()
            )

            total_labelled = int(vals.notna().sum())

            verified_count = int(
                vals.isin(["verified", "true", "yes", "1"]).sum()
            )

            if total_labelled:

                insight_card(
                    "🛡️ Verification",
                    f"{verified_count:,} of {total_labelled:,} labelled listings are marked verified."
                )


        if price_col and filtered[price_col].notna().any():

            p = filtered[price_col].dropna()

            insight_card(
                "📊 Price pattern",
                f"Mean {money(p.mean())}; median {money(p.median())}."
            )


        if avail_col:

            a = filtered[avail_col].dropna()
            a = a[a.between(0, 365)]

            if not a.empty:

                insight_card(
                    "📅 Availability",
                    f"Mean valid availability: {a.mean():.0f} days. Not occupancy."
                )


        st.divider()
        st.caption("Important interpretation note")

        st.caption(
            "This source contains listing and review attributes, not confirmed "
            "reservation transactions, unique guests, occupancy or realised revenue."
        )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    f"Airbnb Property Intelligence · {len(filtered):,} filtered listings · "
    f"Source: {source_name} · "
    f"Updated {datetime.now().strftime('%d %b %Y, %I:%M %p')}"
)
