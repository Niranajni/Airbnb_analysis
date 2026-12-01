import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ================= PAGE CONFIG =================

st.set_page_config(
    page_title="Airbnb Live Analytics",
    page_icon="🏡",
    layout="wide"
)

# ================= COLOUR THEME =================

COLORS = [
    "#A855F7", "#00D9FF", "#FF4DAB",
    "#00E599", "#FFB020", "#477BFF",
    "#FF5C5C", "#E879F9", "#14B8A6"
]

# ================= CUSTOM CSS =================

st.markdown("""
<style>

.stApp {
    background: #050509;
    color: white;
}

[data-testid="stHeader"] {
    background: #050509;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101025,#24143B,#102C3B);
}

h1,h2,h3,h4,p,label {
    color: white !important;
}

.main-title {
    text-align:center;
    font-size:39px;
    font-weight:900;
    color:white;
    letter-spacing:2px;
}

.subtitle {
    text-align:center;
    color:#00D9FF;
    font-size:15px;
    letter-spacing:2px;
}

.section-title {
    font-size:23px;
    font-weight:900;
    color:white;
    padding:12px 0;
}

.metric-card {
    background:linear-gradient(135deg,#17172D,#30164C,#102D3B);
    border:1px solid #9147FF;
    border-radius:16px;
    padding:18px 8px;
    text-align:center;
    box-shadow:0 0 15px #21163B;
    min-height:115px;
}

.metric-card h4 {
    color:#B9A4FF !important;
    font-size:13px;
}

.metric-card h2 {
    color:white !important;
    font-size:27px;
    font-weight:900;
}

div[data-testid="stPlotlyChart"] {
    background:#000000;
    border:1px solid #34344F;
    border-radius:15px;
    padding:8px;
}

.stButton button {
    background:linear-gradient(90deg,#A855F7,#087CFF,#00D9FF);
    color:white;
    border:none;
    border-radius:10px;
    font-weight:bold;
}

.stTabs [data-baseweb="tab"] {
    color:white;
}

.stTabs [aria-selected="true"] {
    color:#00D9FF !important;
}

hr {
    border-color:#35354D;
}

</style>
""", unsafe_allow_html=True)


# ================= GRAPH DESIGN =================

def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#000000",
        plot_bgcolor="#000000",

        font=dict(
            color="white",
            size=12,
            family="Arial"
        ),

        title_font=dict(
            color="white",
            size=19
        ),

        legend=dict(
            font=dict(color="white")
        ),

        xaxis=dict(
            color="white",
            gridcolor="#252535",
            zerolinecolor="#555555"
        ),

        yaxis=dict(
            color="white",
            gridcolor="#252535",
            zerolinecolor="#555555"
        ),

        margin=dict(
            l=35,
            r=25,
            t=65,
            b=45
        ),

        hoverlabel=dict(
            bgcolor="#19152B",
            font_color="white",
            bordercolor="#A855F7"
        )
    )

    return fig


def show_chart(fig):

    fig = style_chart(fig)

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True,
            "displaylogo": False,
            "responsive": True
        }
    )


# ================= COLUMN DETECTION =================

def find_col(data, names):

    columns = {
        str(c).strip().lower(): c
        for c in data.columns
    }

    for name in names:

        if name.lower() in columns:
            return columns[name.lower()]

    return None


# ================= HEADER =================

st.markdown(
    '<div class="main-title">🏡 AIRBNB LIVE ANALYTICS</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    '✦ EXPLORE • DISCOVER • ANALYZE • VISUALIZE ✦'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("---")


# ================= SIDEBAR =================

st.sidebar.markdown("# 🖤 CONTROL CENTER")
st.sidebar.markdown("### ✨ Dashboard Settings")

uploaded_file = st.sidebar.file_uploader(
    "📂 Upload Airbnb Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is None:

    st.markdown(
        "<h2 style='text-align:center;color:white'>"
        "🏡 Welcome to Airbnb Analytics</h2>",
        unsafe_allow_html=True
    )

    st.info("Upload your Airbnb CSV or Excel dataset.")
    st.stop()


# ================= LOAD DATA =================

try:

    if uploaded_file.name.endswith(".csv"):

        df = pd.read_csv(uploaded_file)

    else:

        df = pd.read_excel(uploaded_file)

except Exception as e:

    st.error(f"File Error: {e}")
    st.stop()


if df.empty:

    st.error("Your dataset is empty.")
    st.stop()


# ================= DETECT COLUMNS =================

group_col = find_col(df, [
    "neighbourhood_group",
    "neighborhood_group"
])

location_col = find_col(df, [
    "neighbourhood",
    "neighborhood"
])

room_col = find_col(df, [
    "room_type",
    "property_type"
])

price_col = find_col(df, [
    "price"
])

reviews_col = find_col(df, [
    "number_of_reviews",
    "reviews_count"
])

availability_col = find_col(df, [
    "availability_365",
    "availability"
])

host_verified_col = find_col(df, [
    "host_identity_verified",
    "host_verified"
])

instant_col = find_col(df, [
    "instant_bookable"
])

host_col = find_col(df, [
    "host_id"
])

lat_col = find_col(df, [
    "latitude", "lat"
])

lon_col = find_col(df, [
    "longitude", "long", "lon"
])


# ================= DATA CLEANING =================

if price_col:

    df["_price"] = pd.to_numeric(
        df[price_col].astype(str).str.replace(
            r"[$,]", "", regex=True
        ),
        errors="coerce"
    )

else:

    df["_price"] = float("nan")


if reviews_col:

    df["_reviews"] = pd.to_numeric(
        df[reviews_col], errors="coerce"
    )

else:

    df["_reviews"] = 0


if availability_col:

    df["_availability"] = pd.to_numeric(
        df[availability_col], errors="coerce"
    )

else:

    df["_availability"] = 0


df["_price"] = df["_price"].where(df["_price"] >= 0)


# ================= RESET FILTERS =================

filter_keys = [
    "group_filter",
    "location_filter",
    "room_filter",
    "host_filter",
    "instant_filter"
]

if st.sidebar.button("🔄 RESET ALL FILTERS"):

    for key in filter_keys:
        st.session_state.pop(key, None)

    st.rerun()


# ================= INTERACTIVE FILTERS =================

st.sidebar.markdown("---")
st.sidebar.markdown("### 📍 LOCATION FILTER")

filtered_df = df.copy()


def add_filter(data, column, label, key):

    if column is None:
        return data

    options = sorted(
        data[column].dropna().astype(str).unique()
    )

    selected = st.sidebar.selectbox(
        label,
        ["All"] + options,
        key=key
    )

    if selected != "All":

        data = data[
            data[column].astype(str) == selected
        ]

    return data


filtered_df = add_filter(
    filtered_df,
    group_col,
    "🌍 Neighbourhood Group",
    "group_filter"
)

filtered_df = add_filter(
    filtered_df,
    location_col,
    "📍 Neighbourhood",
    "location_filter"
)

st.sidebar.markdown("### 🛏️ PROPERTY FILTER")

filtered_df = add_filter(
    filtered_df,
    room_col,
    "Room Type",
    "room_filter"
)

st.sidebar.markdown("### 👤 HOST FILTER")

filtered_df = add_filter(
    filtered_df,
    host_verified_col,
    "Host Verified",
    "host_filter"
)

filtered_df = add_filter(
    filtered_df,
    instant_col,
    "Instant Bookable",
    "instant_filter"
)


# ================= PRICE FILTER =================

st.sidebar.markdown("### 💰 PRICE FILTER")

prices = filtered_df["_price"].dropna()

if not prices.empty and prices.min() < prices.max():

    price_range = st.sidebar.slider(
        "Select Price Range",
        float(prices.min()),
        float(prices.max()),
        (
            float(prices.min()),
            float(prices.max())
        )
    )

    filtered_df = filtered_df[
        filtered_df["_price"].between(*price_range)
        | filtered_df["_price"].isna()
    ]


if filtered_df.empty:

    st.warning("No listings found. Please change filters.")
    st.stop()


# ================= DASHBOARD OVERVIEW =================

st.markdown(
    '<div class="section-title">📊 DASHBOARD OVERVIEW</div>',
    unsafe_allow_html=True
)

total = len(filtered_df)

avg_price = filtered_df["_price"].mean()

total_reviews = filtered_df["_reviews"].sum()

avg_availability = filtered_df["_availability"].mean()

kpis = [
    ("🏠 TOTAL LISTINGS", f"{total:,}"),
    ("💰 AVERAGE PRICE",
     f"${avg_price:,.2f}" if pd.notna(avg_price) else "N/A"),
    ("⭐ TOTAL REVIEWS", f"{total_reviews:,.0f}"),
    ("📅 AVG. AVAILABILITY",
     f"{avg_availability:.1f} Days")
]

cols = st.columns(4)

for col, (heading, value) in zip(cols, kpis):

    with col:

        st.markdown(
            f"""
            <div class="metric-card">
                <h4>{heading}</h4>
                <h2>{value}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )


st.markdown("---")


# ================= LIVE ANALYSIS TABS =================

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Overview",
    "💰 Pricing",
    "⭐ Reviews & Availability",
    "📋 Dataset"
])


# ================= TAB 1 =================

with tab1:

    st.markdown(
        '<div class="section-title">🏡 PROPERTY INSIGHTS</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    if room_col:

        room_data = (
            filtered_df[room_col]
            .value_counts()
            .reset_index()
        )

        room_data.columns = ["Room Type", "Listings"]

        with c1:

            fig = px.pie(
                room_data,
                names="Room Type",
                values="Listings",
                hole=0.58,
                color_discrete_sequence=COLORS,
                title="🍩 Room Type Distribution"
            )

            fig.update_traces(
                textinfo="percent+label",
                textfont_color="white"
            )

            show_chart(fig)


    if location_col:

        location_data = (
            filtered_df[location_col]
            .value_counts()
            .head(10)
            .reset_index()
        )

        location_data.columns = [
            "Neighbourhood", "Listings"
        ]

        with c2:

            fig = px.bar(
                location_data,
                x="Neighbourhood",
                y="Listings",
                color="Neighbourhood",
                color_discrete_sequence=COLORS,
                title="📍 Top 10 Neighbourhoods",
                text_auto=True
            )

            fig.update_layout(showlegend=False)

            show_chart(fig)


    if group_col:

        group_data = (
            filtered_df[group_col]
            .value_counts()
            .reset_index()
        )

        group_data.columns = ["Group", "Listings"]

        fig = px.bar(
            group_data,
            x="Group",
            y="Listings",
            color="Group",
            color_discrete_sequence=COLORS,
            title="🌍 Listings by Neighbourhood Group"
        )

        fig.update_layout(showlegend=False)

        show_chart(fig)


# ================= TAB 2 =================

with tab2:

    st.markdown(
        '<div class="section-title">💎 PRICE & REVENUE INSIGHTS</div>',
        unsafe_allow_html=True
    )

    price_df = filtered_df.dropna(
        subset=["_price"]
    )

    price_df = price_df[
        price_df["_price"] > 0
    ]

    if not price_df.empty:

        c3, c4 = st.columns(2)

        with c3:

            fig = px.histogram(
                price_df,
                x="_price",
                nbins=35,
                color_discrete_sequence=["#00D9FF"],
                title="💰 Price Distribution"
            )

            show_chart(fig)


        if room_col:

            room_price = (
                price_df.groupby(room_col)["_price"]
                .mean()
                .reset_index()
            )

            with c4:

                fig = px.bar(
                    room_price,
                    x=room_col,
                    y="_price",
                    color=room_col,
                    color_discrete_sequence=COLORS,
                    text_auto=".2f",
                    title="✨ Average Price by Room Type"
                )

                fig.update_layout(showlegend=False)

                show_chart(fig)


        fig = px.box(
            price_df,
            x=room_col if room_col else None,
            y="_price",
            color=room_col if room_col else None,
            color_discrete_sequence=COLORS,
            title="📦 Price Comparison & Outliers"
        )

        show_chart(fig)

    else:

        st.info("No valid price data available.")


# ================= TAB 3 =================

with tab3:

    st.markdown(
        '<div class="section-title">⭐ GUEST & AVAILABILITY INSIGHTS</div>',
        unsafe_allow_html=True
    )

    c5, c6 = st.columns(2)

    if reviews_col:

        with c5:

            fig = px.histogram(
                filtered_df,
                x="_reviews",
                nbins=30,
                color_discrete_sequence=["#FF4DAB"],
                title="⭐ Reviews Distribution"
            )

            show_chart(fig)


        scatter_df = filtered_df.dropna(
            subset=["_price", "_reviews"]
        )

        if not scatter_df.empty:

            with c6:

                fig = px.scatter(
                    scatter_df,
                    x="_reviews",
                    y="_price",
                    color=room_col if room_col else None,
                    color_discrete_sequence=COLORS,
                    opacity=0.8,
                    title="📈 Price vs Reviews",
                    hover_data=[c for c in [
                        location_col, room_col
                    ] if c]
                )

                fig.update_traces(
                    marker=dict(size=9)
                )

                show_chart(fig)


    if availability_col:

        availability_df = filtered_df.dropna(
            subset=["_availability"]
        )

        fig = px.histogram(
            availability_df,
            x="_availability",
            nbins=30,
            color_discrete_sequence=["#A855F7"],
            title="📅 Availability Distribution"
        )

        show_chart(fig)


# ================= TAB 4 =================

with tab4:

    st.markdown(
        '<div class="section-title">📋 EXPLORE YOUR DATASET</div>',
        unsafe_allow_html=True
    )

    st.write(
        f"Showing {len(filtered_df):,} listings"
    )

    st.dataframe(
        filtered_df.drop(
            columns=[
                "_price",
                "_reviews",
                "_availability"
            ],
            errors="ignore"
        ),
        use_container_width=True,
        hide_index=True
    )

    csv = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "📥 DOWNLOAD FILTERED DATA",
        csv,
        "Airbnb_Analysis.csv",
        "text/csv"
    )


# ================= FOOTER =================

st.markdown("---")

st.markdown("""
<div style="
background:linear-gradient(90deg,#241044,#102D42,#40142E);
padding:25px;
border-radius:15px;
text-align:center;
border:1px solid #A855F7;
">

<h2 style="color:white;">🏡 AIRBNB LIVE ANALYTICS</h2>

<p style="color:#00D9FF;">
EXPLORE • DISCOVER • ANALYZE
</p>

<p style="color:#F472B6;">
Created with Python | Streamlit | Pandas | Plotly
</p>

</div>
""", unsafe_allow_html=True)
