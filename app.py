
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
# Sidebar upload + dropdown navigation | Main analytics | Right insights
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
    "Emerald & Teal": [
        "#2FD0A3", "#35C5C8", "#4C9FE8",
        "#8A83E8", "#E8B95B", "#F28B79"
    ],
    "Vivid": px.colors.qualitative.Bold,
    "Pastel": px.colors.qualitative.Pastel,
    "Sunset": [
        "#F28B79", "#E8B95B", "#CB78A8",
        "#8A83E8", "#4C9FE8"
    ],
    "Ocean": [
        "#155E75", "#0E7490", "#0891B2",
        "#38BDF8", "#818CF8", "#A78BFA"
    ],
}

ALIASES = {
    "listing_id": ["id", "listing_id"],
    "listing_name": ["name", "NAME", "listing_name"],
    "host_id": ["host_id", "hostid"],
    "host_name": ["host_name", "hostname"],
    "host_verified": ["host_identity_verified", "host_verified"],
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
    "latitude": ["lat", "latitude"],
    "longitude": ["long", "longitude", "lng"],
    "country": ["country"],
    "country_code": ["country_code", "countrycode"],
    "instant_bookable": ["instant_bookable"],
    "cancellation_policy": ["cancellation_policy"],
    "room_type": ["room_type", "property_type"],
    "construction_year": ["construction_year", "year_built"],
    "price": ["price", "nightly_price"],
    "service_fee": ["service_fee"],
    "minimum_nights": ["minimum_nights", "min_nights"],
    "reviews": [
        "number_of_reviews",
        "reviews_count",
        "number_reviews"
    ],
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
    text = text.str.replace(
        r"[$,£€₹\s]",
        "",
        regex=True
    )
    text = text.str.replace(
        r"[^0-9.\-]",
        "",
        regex=True
    )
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
        # Try semicolon delimiter if the file was not parsed correctly.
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
        key=key
    )


def page_heading(title, subtitle):
    page_images = {
        "Overview dashboard": "https://images.unsplash.com/photo-1511818966892-d7d671e672a2?auto=format&fit=crop&w=1200&q=75",
        "Location & listings analysis": "https://images.unsplash.com/photo-1519501025264-65ba15a82390?auto=format&fit=crop&w=1200&q=75",
        "Pricing analysis": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1200&q=75",
        "Room type & property analysis": "https://images.unsplash.com/photo-1600566753086-00f18fb6b3ea?auto=format&fit=crop&w=1200&q=75",
        "Host analysis": "https://images.unsplash.com/photo-1560518883-ce09059eeffa?auto=format&fit=crop&w=1200&q=75",
        "Customer preferences": "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?auto=format&fit=crop&w=1200&q=75",
        "Reviews & ratings analysis": "https://images.unsplash.com/photo-1513694203232-719a280e022f?auto=format&fit=crop&w=1200&q=75",
        "Availability analysis": "https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1200&q=75",
        "Outliers & anomaly detection": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=75",
        "Data explorer": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1200&q=75",
        "Data cleaning & quality": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1200&q=75",
        "Insights & recommendations": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=1200&q=75",
        "Reports & downloads": "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=1200&q=75",
    }

    image_url = page_images.get(
        title.lower(),
        page_images["Overview dashboard"]
    )

    st.markdown(
        f"""
        <div class='page-banner'
        style="background-image:
        linear-gradient(90deg,rgba(5,17,29,.90),rgba(5,17,29,.55)),
        url('{image_url}'),
        linear-gradient(110deg,#183447,#24534D);">

            <div class='eyebrow'>PROPERTY INTELLIGENCE</div>
            <div class='page-banner-title'>{html.escape(title)}</div>

        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(subtitle)


def metric_row(items):
    if not items:
        return

    cols = st.columns(len(items))

    for box, (label, value, hint) in zip(cols, items):
        with box:
            st.metric(label, value, help=hint)


def empty_state(message):
    st.info(message)


def download_frame(label, frame, filename, key):
    st.download_button(
        label,
        data=frame.to_csv(index=False).encode("utf-8-sig"),
        file_name=filename,
        mime="text/csv",
        width="stretch",
        key=key,
    )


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
    fill_categories=True,
    invalidate_bad_values=True
):
    out = frame.copy()

    if remove_duplicates:
        out = out.drop_duplicates(keep="first").copy()

    if fix_locations and "neighbourhood_group" in out.columns:
        out["neighbourhood_group"] = out["neighbourhood_group"].replace({
            "manhatan": "Manhattan",
            "Manhatan": "Manhattan",
            "brookln": "Brooklyn",
            "Brookln": "Brooklyn",
        })

    if fill_categories:
        for c in [
            "name",
            "host_name",
            "host_identity_verified",
            "neighbourhood_group",
            "neighbourhood",
            "room_type",
            "instant_bookable",
            "cancellation_policy"
        ]:
            if c in out.columns:
                out[c] = out[c].fillna("Unknown")

    if invalidate_bad_values:

        if "minimum_nights" in out.columns:
            out.loc[
                out["minimum_nights"] < 0,
                "minimum_nights"
            ] = np.nan

        if "availability_365" in out.columns:
            out.loc[
                ~out["availability_365"].between(0, 365),
                "availability_365"
            ] = np.nan

        if "review_rate_number" in out.columns:
            out.loc[
                ~out["review_rate_number"].between(1, 5),
                "review_rate_number"
            ] = np.nan

        if "lat" in out.columns:
            out.loc[
                ~out["lat"].between(-90, 90),
                "lat"
            ] = np.nan

        if "long" in out.columns:
            out.loc[
                ~out["long"].between(-180, 180),
                "long"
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

        s = frame[c].dropna()

        if len(s) < 4:
            continue

        q1 = s.quantile(.25)
        q3 = s.quantile(.75)
        iqr = q3 - q1

        low = q1 - 1.5 * iqr
        high = q3 + 1.5 * iqr

        col_flag = (
            frame[c].notna()
            & ((frame[c] < low) | (frame[c] > high))
        )

        count = int(col_flag.sum())

        rows.append({
            "Column": c,
            "Valid values": int(s.size),
            "Lower bound": low,
            "Upper bound": high,
            "Outlier count": count,
            "Outlier %": round(
                count / max(int(s.size), 1) * 100,
                2
            ),
        })

        flags |= col_flag

    report = pd.DataFrame(rows)

    return report, flags


# ============================================================
# LEFT SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown(
        """
        <div class='brand'>
            <span class='brand-icon'>⌂</span>
            <div>
                <b>AIRBNB</b>
                <small>PROPERTY INTELLIGENCE</small>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption("HOSPITALITY ANALYTICS WORKSPACE")

    st.markdown("### 📂 CSV Upload")

    uploaded = st.file_uploader(
        "Upload Airbnb CSV",
        type=["csv"],
        key="airbnb_upload",
        help="Upload your Airbnb_Open_Data.csv file."
    )

    if uploaded is not None:
        st.success(f"Loaded: {uploaded.name}")

    st.markdown("---")
    st.markdown("### 🧭 Navigation")

    selected_page = st.selectbox(
        "Select analysis page",
        PAGES,
        index=0,
        key="airbnb_page_nav"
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
            st.error(f"Could not read {local_file.name}: {exc}")
            st.stop()


if raw is None:

    st.markdown("""
    <div class='hero'>
      <div class='hero-kicker'>AIRBNB PROPERTY INTELLIGENCE</div>
      <h1>Understand your property market.</h1>
      <p>
        Upload an Airbnb CSV to explore listing locations,
        prices, room types, hosts, guest reviews and availability.
      </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "Upload your Airbnb CSV using the uploader at the top "
        "of the left sidebar to start."
    )

    st.stop()


if raw.empty or raw.shape[1] == 0:
    st.error("The selected CSV contains no data or readable columns.")
    st.stop()


source = raw.copy()
df = normalize_headers(raw)

COL = {
    role: find_col(df, candidates)
    for role, candidates in ALIASES.items()
}

# Canonical fallback mapping.
for role, candidates in ALIASES.items():

    target = norm_col(candidates[0])
    found = COL.get(role)

    if found and target not in df.columns and found != target:

        df = df.rename(columns={found: target})

        COL = {
            r: (target if c == found else c)
            for r, c in COL.items()
        }


# Convert numeric and currency fields.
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


# Convert date.
if COL.get("last_review"):

    df[COL["last_review"]] = pd.to_datetime(
        df[COL["last_review"]],
        errors="coerce"
    )


# Trim text without filling numerical missing values.
for c in df.select_dtypes(
    include=["object", "string"]
).columns:

    df[c] = (
        df[c]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )


# Known location spelling corrections.
if COL.get("borough"):

    bc = COL["borough"]

    df[bc] = df[bc].replace({
        "manhatan": "Manhattan",
        "Manhatan": "Manhattan",
        "brookln": "Brooklyn",
        "Brookln": "Brooklyn"
    })


# Preserve uploaded source; exclude exact duplicate rows in default analysis.
analysis_base = df.drop_duplicates(keep="first").copy()


# ============================================================
# THEME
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
# CUSTOM CSS
# ============================================================

st.markdown(f"""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap'
);

.stApp {{
    background:{theme['bg']};
    color:{theme['text']};
    font-family:'DM Sans',Arial,sans-serif;
}}

[data-testid="stHeader"] {{
    background:transparent;
}}

.block-container {{
    max-width:1780px;
    padding-top:1.05rem;
    padding-bottom:2.8rem;
}}

[data-testid="stSidebar"] {{
    background:{theme['panel']};
    border-right:1px solid {theme['border']};
}}

[data-testid="stSidebar"] * {{
    color:{theme['text']};
}}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p {{
    color:{theme['muted']} !important;
}}

[data-testid="stSidebar"] [data-baseweb="select"] > div {{
    background:{theme['panel2']} !important;
    border-color:{theme['border']} !important;
}}

[data-testid="stSidebar"] [data-baseweb="select"] * {{
    color:{theme['text']} !important;
}}

[data-testid="stFileUploaderDropzone"] {{
    background:{theme['panel2']} !important
