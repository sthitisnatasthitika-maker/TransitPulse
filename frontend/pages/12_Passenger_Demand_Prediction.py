from frontend.auth import require_login
import streamlit as st
from datetime import date

from auth import require_login
from transitpulse_utils import add_sidebar_links, page_intro, apply_modern_page_style
from transitpulse_features import load_gtfs, scheduled_stop_activity


st.set_page_config(
    page_title="Passenger Demand Insights | TransitPulse",
    page_icon="📈",
    layout="wide",
)

# Run authentication exactly once. Calling require_login() twice creates
# duplicate sidebar buttons (such as Logout) with the same Streamlit ID.
user = require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro(
    "📈 Passenger Demand Insights",
    "Explore where the timetable schedules the most bus activity.",
)

st.info(
    "Data limitation: passenger boarding counts are not included in this project. "
    "The chart below is a scheduled-service activity indicator, not a measured "
    "or AI-predicted passenger count."
)

try:
    data = load_gtfs()
except Exception as exc:
    st.error(f"Could not load timetable data: {exc}")
    st.stop()

routes, trips, times, stops, calendar = data

c1, c2 = st.columns(2)
selected_date = c1.date_input("Date", value=date.today())
hour = c2.slider("Hour of day", 0, 23, 8)

activity = scheduled_stop_activity(selected_date, hour, data)

if activity.empty:
    st.warning(
        "No scheduled departures were found for this date and hour "
        "in the supplied calendar."
    )
else:
    st.metric("Stops with scheduled service", len(activity))
    st.subheader("Stops with the most scheduled departures")
    st.bar_chart(
        activity.head(20).set_index("stop_name")["Scheduled departures"]
    )
    st.dataframe(
        activity.head(50).rename(columns={"stop_name": "Bus stop"}),
        use_container_width=True,
        hide_index=True,
    )
    st.caption(
        "This helps identify timetable activity only. Real passenger-demand "
        "forecasting requires historical passenger counts, ticketing or boarding data."
    )
