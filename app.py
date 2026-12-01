# =========================================================
# CUTE PASTEL THEME 🌷
# Replace your current CSS and header with this section
# =========================================================

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #fff5f8 0%, #f8f3ff 55%, #fff8ed 100%);
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f7c8d8 0%, #e4d5ff 55%, #d9f3ed 100%);
    }

    [data-testid="stSidebar"] * {
        color: #573d62 !important;
    }

    [data-testid="stSidebar"] [data-baseweb="select"] * {
        color: #3d2b42 !important;
    }

    [data-testid="stSidebar"] input {
        color: #3d2b42 !important;
    }

    .cute-hero {
        background: linear-gradient(120deg, #e9b8cc, #cbb8f0, #b7e5dc);
        border-radius: 28px;
        padding: 30px;
        margin-bottom: 24px;
        box-shadow: 0 10px 28px rgba(140, 100, 150, 0.16);
        border: 1px solid rgba(255,255,255,0.8);
    }

    .cute-hero h1 {
        color: #4b315a;
        font-size: 2.5rem;
        margin: 0;
        font-weight: 800;
    }

    .cute-hero p {
        color: #624d70;
        font-size: 1.05rem;
        margin: 10px 0 0 0;
    }

    .cute-pill {
        display: inline-block;
        background: rgba(255,255,255,0.65);
        color: #684b79;
        border-radius: 30px;
        padding: 7px 14px;
        font-size: 0.85rem;
        font-weight: 700;
        margin-bottom: 12px;
    }

    div[data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.88);
        border: 1px solid #f0d9e8;
        border-radius: 22px;
        padding: 18px;
        box-shadow: 0 6px 18px rgba(150, 110, 150, 0.10);
    }

    div[data-testid="stMetric"] label {
        color: #9a6b91 !important;
        font-weight: 700;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: #6f4b86 !important;
        font-weight: 800;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        background: linear-gradient(90deg, #dca6c1, #b8a4e0);
        color: white;
        border: none;
        border-radius: 16px;
        font-weight: 700;
        padding: 10px 16px;
        box-shadow: 0 4px 12px rgba(150, 110, 170, 0.16);
        transition: 0.2s ease;
    }

    div.stButton > button:hover,
    div.stDownloadButton > button:hover {
        background: linear-gradient(90deg, #c98db0, #a38bd4);
        color: white;
        transform: translateY(-2px);
    }

    [data-testid="stSelectbox"] > label,
    [data-testid="stSlider"] > label,
    [data-testid="stTextInput"] > label {
        color: #704e7e !important;
        font-weight: 700;
    }

    h2, h3 {
        color: #77558d;
    }

    [data-testid="stPlotlyChart"] {
        background: rgba(255, 255, 255, 0.75);
        border: 1px solid #f1dce9;
        border-radius: 22px;
        padding: 8px;
        box-shadow: 0 5px 18px rgba(150, 110, 150, 0.08);
    }

    </style>
    """,
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="cute-hero">
        <div class="cute-pill">✨ YOUR LITTLE AIRBNB CORNER ✨</div>
        <h1>🏡 Airbnb Explorer</h1>
        <p>
            A cozy place to explore stays, discover lovely neighbourhoods,
            compare prices, and find your next favourite spot. 🌷
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
