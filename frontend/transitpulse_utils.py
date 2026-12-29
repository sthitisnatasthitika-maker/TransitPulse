import requests
import os
import pandas as pd
import streamlit as st

# API_URL = os.getenv("TRANSITPULSE_API_URL", "http://127.0.0.1:8001")
# API_URL = os.getenv("TRANSITPULSE_API_URL", "http://127.0.0.1:8002")
# try:
#     API_URL = st.secrets.get("TRANSITPULSE_API_URL", API_URL)
# except Exception:
#     pass
# REQUEST_TIMEOUT = 15

API_URL = os.getenv(
    "TRANSITPULSE_API_URL",
    "https://transitpulse-2m3b.onrender.com"
)

try:
    API_URL = st.secrets.get("TRANSITPULSE_API_URL", API_URL)
except Exception:
    pass

REQUEST_TIMEOUT = 30

@st.cache_data(ttl=45, show_spinner=False)
def get_stops():
    response = requests.get(
        f"{API_URL}/bus-stops",
        params={"limit": 5000, "offset": 0},
        timeout=REQUEST_TIMEOUT,
    )
    response.raise_for_status()
    payload = response.json()
    return payload.get("bus_stops", []) if isinstance(payload, dict) else payload

def stops_frame():
    return pd.DataFrame(get_stops())

def stop_title(row):
    name = row.get("stop_name")
    if pd.isna(name) or not str(name).strip():
        name = "Unnamed bus stop"
    return str(name)

def open_stop(row):
    st.session_state["selected_bus_stop"] = row.to_dict()
    st.switch_page("pages/5_Bus_Stop_Details.py")

def page_intro(title, subtitle):
    st.title(title)
    st.caption(subtitle)

def add_sidebar_links():
    """Passenger-only navigation. Admin tools are grouped behind the Admin Portal."""
    with st.sidebar:
        st.markdown("## 🚌 TransitPulse")
        st.caption("Public Transport • Passenger Portal")
        st.page_link("app.py", label="Home", icon="🏠")
        st.page_link("pages/1_Bus_Stop_Search.py", label="Bus Stop Search", icon="🔎")
        st.page_link("pages/2_Interactive_Map.py", label="Interactive Map", icon="🗺️")
        st.page_link("pages/3_Bus_Stop_Directory.py", label="Bus Stop Directory", icon="📍")
        st.page_link("pages/5_Bus_Stop_Details.py", label="Bus Stop Details", icon="📌")
        st.page_link("pages/9_Bus_Details.py", label="Bus Details & Timings", icon="🚌")
        st.divider()
        st.markdown("**Smart travel tools**")
        st.page_link("pages/10_Smart_Bus_Recommendation.py", label="Smart Bus Recommendation", icon="✨")
        st.page_link("pages/11_Intelligent_Route_Comparison.py", label="Route Comparison", icon="⚖️")
        st.page_link("pages/12_Passenger_Demand_Prediction.py", label="Passenger Demand Insights", icon="📈")
        st.page_link("pages/13_AI_Crowd_Prediction.py", label="Bus Crowd Activity", icon="👥")
        st.page_link("pages/14_Smart_Complaint_Analysis.py", label="Passenger Feedback", icon="📝")



def apply_modern_page_style():
    """Modern consistent styling for all TransitPulse pages."""

    st.markdown("""
    <style>

    /* Main page background */
    .stApp {
        background: linear-gradient(
            135deg, #f1f6fa, #e8f3f5, #f7fafc
        );
    }

    /* Page headings */
    h1, h2, h3 {
        color: #12334e !important;
        font-weight: 800 !important;
    }

    /* Section headings */
    h2 {
        border-left: 5px solid #0c9995;
        padding-left: 12px;
        margin-top: 25px;
    }

    /* Cards */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: white;
        border: 1px solid #dce9ed;
        border-radius: 18px;
        padding: 15px;
        box-shadow: 0 8px 22px rgba(16, 45, 65, 0.07);
    }

    /* Input fields */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTimeInput input,
    .stTextArea textarea {
        border-radius: 12px !important;
        border: 1px solid #b9d5dc !important;
        background: white !important;
    }

    /* Dropdowns */
    [data-testid="stSelectbox"] > div {
        border-radius: 12px;
    }

    /* Buttons */
    .stButton button,
    .stFormSubmitButton button {
        background: linear-gradient(
            100deg, #087f83, #12aaa0
        );
        color: white !important;
        border: none;
        border-radius: 12px;
        padding: 10px 20px;
        font-weight: 700;
        transition: 0.2s;
    }

    .stButton button:hover,
    .stFormSubmitButton button:hover {
        background: #075e68;
        transform: translateY(-2px);
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background: white;
        border-radius: 16px;
        padding: 18px;
        border: 1px solid #dce9ed;
        box-shadow: 0 5px 18px rgba(16,45,65,0.06);
    }

    [data-testid="stMetricValue"] {
        color: #087f83;
        font-weight: 800;
    }

    /* Tables */
    [data-testid="stDataFrame"] {
        border-radius: 15px;
        border: 1px solid #dce9ed;
        overflow: hidden;
    }

    /* Expanders */
    [data-testid="stExpander"] {
        background: white;
        border-radius: 14px;
        border: 1px solid #dce9ed;
    }

    /* Alerts */
    [data-testid="stAlert"] {
        border-radius: 14px;
    }

    /* Forms */
    [data-testid="stForm"] {
        background: white;
        padding: 22px;
        border-radius: 18px;
        border: 1px solid #dce9ed;
        box-shadow: 0 8px 22px rgba(16,45,65,0.06);
    }

    </style>
    """, unsafe_allow_html=True)
