# import pandas as pd
# import streamlit as st
# from transitpulse_utils import get_stops, page_intro, add_sidebar_links

# from auth import require_login
# st.set_page_config(page_title="TransitPulse", page_icon="🚌", layout="wide")
# require_login()

# add_sidebar_links()
# page_intro("🚌 TransitPulse", "Make better public-transport decisions with bus stops, scheduled services and journey tools.")
# st.markdown("### Where would you like to go?")
# st.write("Search for a bus stop, check scheduled services, or compare journeys to your destination.")
# try:
#     stop_count = len(pd.DataFrame(get_stops()))
#     st.metric("Bus stops available", f"{stop_count:,}")
# except Exception:
#     st.info("Bus-stop search is temporarily unavailable. Please try again later.")

# st.divider()
# st.subheader("Passenger travel tools")
# passenger_cards = [
#     ("✨ Smart Bus Recommendation", "Find a scheduled bus for your journey.", "pages/10_Smart_Bus_Recommendation.py"),
#     ("⚖️ Compare Bus Routes", "Compare journey time and number of stops.", "pages/11_Intelligent_Route_Comparison.py"),
#     ("🔎 Bus Stop Search", "Find a stop and check the buses serving it.", "pages/1_Bus_Stop_Search.py"),
#     ("🗺️ Interactive Map", "Explore bus stops on a map.", "pages/2_Interactive_Map.py"),
#     ("🚌 Bus Details & Timings", "See route numbers, destinations and scheduled times.", "pages/9_Bus_Details.py"),
#     ("👥 Bus Crowd Activity", "Check scheduled bus frequency; this is not live occupancy.", "pages/13_AI_Crowd_Prediction.py"),
#     ("📈 Passenger Demand Insights", "Explore stops with frequent scheduled services.", "pages/12_Passenger_Demand_Prediction.py"),
#     ("📝 Passenger Feedback", "Send a complaint or suggestion for review.", "pages/14_Smart_Complaint_Analysis.py"),
# ]
# for start in range(0, len(passenger_cards), 2):
#     cols = st.columns(2)
#     for col, (title, description, target) in zip(cols, passenger_cards[start:start + 2]):
#         with col:
#             with st.container(border=True):
#                 st.subheader(title)
#                 st.write(description)

# st.caption("Timetable information is scheduled data. Actual arrival times may vary. Live vehicle tracking and real passenger occupancy are not included in the supplied data.")


# import pandas as pd
# import streamlit as st

# from transitpulse_utils import get_stops, page_intro, add_sidebar_links
# from auth import require_login

# st.set_page_config(
#     page_title="TransitPulse",
#     page_icon="🚌",
#     layout="wide"
# )

# require_login()
# add_sidebar_links()

# page_intro(
#     "🚌 TransitPulse",
#     "Make better public-transport decisions with bus stops, scheduled services and journey tools."
# )

# st.markdown("### Where would you like to go?")
# st.write(
#     "Search for a bus stop, check scheduled services, "
#     "or compare journeys to your destination."
# )

# try:
#     stop_count = len(pd.DataFrame(get_stops()))
#     st.metric("Bus stops available", f"{stop_count:,}")
# except Exception:
#     st.info("Bus-stop search is temporarily unavailable. Please try again later.")

# st.divider()
# st.subheader("Passenger travel tools")

# passenger_cards = [
#     ("✨ Smart Bus Recommendation", "Find a scheduled bus for your journey.", "pages/10_Smart_Bus_Recommendation.py"),
#     ("⚖️ Compare Bus Routes", "Compare journey time and number of stops.", "pages/11_Intelligent_Route_Comparison.py"),
#     ("🔎 Bus Stop Search", "Find a stop and check the buses serving it.", "pages/1_Bus_Stop_Search.py"),
#     ("🗺️ Interactive Map", "Explore bus stops on a map.", "pages/2_Interactive_Map.py"),
#     ("🚌 Bus Details & Timings", "See route numbers, destinations and scheduled times.", "pages/9_Bus_Details.py"),
#     ("👥 Bus Crowd Activity", "Check scheduled bus frequency; this is not live occupancy.", "pages/13_AI_Crowd_Prediction.py"),
#     ("📈 Passenger Demand Insights", "Explore stops with frequent scheduled services.", "pages/12_Passenger_Demand_Prediction.py"),
#     ("📝 Passenger Feedback", "Send a complaint or suggestion for review.", "pages/14_Smart_Complaint_Analysis.py"),
# ]

# for start in range(0, len(passenger_cards), 2):
#     cols = st.columns(2)

#     for col, (title, description, target) in zip(
#         cols, passenger_cards[start:start + 2]
#     ):
#         with col:
#             with st.container(border=True):
#                 if st.button(
#                     title,
#                     key=f"nav_{target}",
#                     use_container_width=True
#                 ):
#                     st.switch_page(target)

#                 st.write(description)

# st.caption(
#     "Timetable information is scheduled data. Actual arrival times may vary. "
#     "Live vehicle tracking and real passenger occupancy are not included "
#     "in the supplied data."
# )



import pandas as pd
import streamlit as st
API_URL = "https://transitpulse-2m3b.onrender.com"

from transitpulse_utils import get_stops, page_intro, add_sidebar_links
from auth import require_login

st.set_page_config(
    page_title="TransitPulse | Smart Transit",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>

/* Sidebar welcome message */
[data-testid="stSidebar"] [data-testid="stAlert"] {
    background: #d1fae5 !important;
    border: 1px solid #10b981 !important;
    border-radius: 12px !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] p,
[data-testid="stSidebar"] [data-testid="stAlert"] div {
    color: #064e3b !important;
    font-weight: 700 !important;
}

/* Sidebar email link */
[data-testid="stSidebar"] a {
    color: #60d5e8 !important;
    font-weight: 600 !important;
}

/* Logout and other sidebar buttons */
[data-testid="stSidebar"] .stButton button {
    background: linear-gradient(135deg, #0d9488, #0f766e) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    padding: 12px !important;
}

/* Button hover */
[data-testid="stSidebar"] .stButton button:hover {
    background: #115e59 !important;
    color: #ffffff !important;
    border: 1px solid #5eead4 !important;
}

/* Keep main page background attractive */
.stApp {
    background-color: #f3f7fb;
}

/* Fix invisible form labels */
.stTextInput label,
.stTextArea label,
.stSelectbox label,
.stNumberInput label,
.stRadio label,
.stCheckbox label,
.stDateInput label {
    color: #222222 !important;
    font-weight: 600 !important;
}

/* Fix TransitPulse heading visibility */
.stApp h1,
.stApp h2,
.stApp h3 {
    color: #172554 !important;
    opacity: 1 !important;
    font-weight: 800 !important;
}

/* Fix welcome message */
.stApp [data-testid="stMarkdownContainer"] h1,
.stApp [data-testid="stMarkdownContainer"] h2,
.stApp [data-testid="stMarkdownContainer"] p {
    color: #172554 !important;
    opacity: 1 !important;
}

/* Improve tab visibility */
.stTabs [data-baseweb="tab"] {
    color: #172554 !important;
    opacity: 1 !important;
}
</style>
""", unsafe_allow_html=True)

require_login()
add_sidebar_links()

# -------------------- CUSTOM DESIGN --------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #f4f7fb;
}

[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #101f35;
}

[data-testid="stSidebar"] * {
    color: #eaf2ff;
}

[data-testid="stSidebar"] hr {
    border-color: #31445f;
}

.hero {
    background: linear-gradient(120deg, #102b46 0%, #087e83 100%);
    padding: 38px 40px;
    border-radius: 22px;
    color: white;
    margin-bottom: 28px;
    box-shadow: 0 12px 30px rgba(16, 43, 70, 0.15);
}

.hero h1 {
    color: white;
    font-size: 38px;
    font-weight: 800;
    margin: 0 0 10px 0;
}

.hero p {
    color: #d9f2f1;
    font-size: 16px;
    margin: 0;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.16);
    color: white;
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 30px;
    padding: 6px 13px;
    font-size: 12px;
    margin-bottom: 15px;
}

.section-heading {
    color: #142d46;
    font-size: 24px;
    font-weight: 750;
    margin: 12px 0 5px 0;
}

.section-subtitle {
    color: #718096;
    font-size: 14px;
    margin-bottom: 20px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e4eaf1;
    padding: 18px 20px;
    border-radius: 16px;
    box-shadow: 0 4px 14px rgba(25, 50, 75, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #64748b;
}

[data-testid="stMetricValue"] {
    color: #087e83;
    font-weight: 800;
}

div.stButton > button {
    background: #ffffff;
    color: #17324d;
    border: 1px solid #e0e8ef;
    border-radius: 11px;
    min-height: 48px;
    font-weight: 650;
    transition: all 0.2s ease;
}

div.stButton > button:hover {
    background: #eaf8f7;
    border-color: #0b9692;
    color: #087e83;
    transform: translateY(-2px);
}

div.stButton > button:focus {
    box-shadow: 0 0 0 2px #0b9692;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #e4eaf1;
    border-radius: 16px;
    padding: 10px;
    box-shadow: 0 5px 16px rgba(25, 50, 75, 0.04);
}

.card-description {
    color: #718096;
    font-size: 13px;
    min-height: 42px;
    padding: 8px 5px 2px 5px;
}

.footer {
    text-align: center;
    color: #8795a5;
    font-size: 12px;
    padding: 25px 0 5px 0;
}

</style>
""", unsafe_allow_html=True)

# -------------------- HERO SECTION --------------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">SMART MOBILITY • BETTER JOURNEYS</div>
    <h1>🚌 Welcome to TransitPulse</h1>
    <p>Your smarter way to explore bus stops, scheduled services
    and public transport journeys.</p>
</div>
""", unsafe_allow_html=True)

# -------------------- OVERVIEW --------------------

try:
    stops = get_stops()
    stop_count = len(pd.DataFrame(stops))
except Exception:
    stop_count = None

metric1, metric2, metric3 = st.columns(3)

with metric1:
    st.metric(
        "📍 Bus Stops Available",
        f"{stop_count:,}" if stop_count is not None else "Unavailable"
    )

with metric2:
    st.metric("🧭 Travel Tools", "8")

with metric3:
    st.metric("🌐 Platform", "TransitPulse")

st.markdown("---")

# -------------------- NAVIGATION CARDS --------------------

st.markdown(
    '<div class="section-heading">Explore TransitPulse</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="section-subtitle">Choose a service to plan and explore your journey.</div>',
    unsafe_allow_html=True
)

passenger_cards = [
    (
        "✨ Smart Bus Recommendation",
        "Find scheduled buses for your selected origin and destination.",
        "pages/10_Smart_Bus_Recommendation.py"
    ),
    (
        "⚖️ Compare Bus Routes",
        "Compare journey duration, stops and available connections.",
        "pages/11_Intelligent_Route_Comparison.py"
    ),
    (
        "🔎 Bus Stop Search",
        "Search bus stops and explore the services available.",
        "pages/1_Bus_Stop_Search.py"
    ),
    (
        "🗺️ Interactive Map",
        "Explore bus stops and their locations on the map.",
        "pages/2_Interactive_Map.py"
    ),
    (
        "🚌 Bus Details & Timings",
        "View bus routes, destinations and scheduled timings.",
        "pages/9_Bus_Details.py"
    ),
    (
        "👥 Bus Crowd Activity",
        "Explore scheduled service frequency and crowd insights.",
        "pages/13_AI_Crowd_Prediction.py"
    ),
    (
        "📈 Passenger Demand Insights",
        "Discover stops with frequent scheduled bus services.",
        "pages/12_Passenger_Demand_Prediction.py"
    ),
    (
        "📝 Passenger Feedback",
        "Submit a complaint, suggestion or passenger feedback.",
        "pages/14_Smart_Complaint_Analysis.py"
    ),
]

for start in range(0, len(passenger_cards), 2):
    columns = st.columns(2, gap="large")

    for col, (title, description, target) in zip(
        columns, passenger_cards[start:start + 2]
    ):
        with col:
            with st.container(border=True):
                if st.button(
                    title,
                    key=f"nav_{target}",
                    use_container_width=True
                ):
                    st.switch_page(target)

                st.markdown(
                    f'<div class="card-description">{description}</div>',
                    unsafe_allow_html=True
                )

# -------------------- FOOTER --------------------

st.markdown("""
<div class="footer">
    TransitPulse • Smart Public Transport Information Platform<br>
    Timetable information is scheduled data. Actual arrival times may vary.
</div>
""", unsafe_allow_html=True)
