import streamlit as st
from datetime import date
from transitpulse_utils import add_sidebar_links, page_intro, apply_modern_page_style
from transitpulse_features import load_gtfs, stop_options, departures_at_stop

from auth import require_login
st.set_page_config(page_title="Crowd Activity Estimate | TransitPulse", page_icon="👥", layout="wide")
require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro("👥 Bus Crowd Activity", "Check how many buses are scheduled at a stop around a selected hour.")
st.warning("This is NOT a real passenger crowd prediction. The provided data has no passenger counts, vehicle capacity or live occupancy. The indicator below shows scheduled bus frequency only.")
try:
    data = load_gtfs()
except Exception as exc:
    st.error(f"Could not load timetable data: {exc}")
    st.stop()
routes, trips, times, stops, calendar = data
options = stop_options(stops)
a, b, c = st.columns(3)
stop_label = a.selectbox("Bus stop", list(options))
selected_date = b.date_input("Date", value=date.today())
hour = c.slider("Hour", 0, 23, 8)
services = departures_at_stop(options[stop_label], selected_date, hour, data)
count = len(services)
st.subheader(f"Scheduled buses at {stop_label}")
st.metric("Departures in this hour", count)
if count == 0:
    st.info("No scheduled departures were found in this hour.")
elif count <= 2:
    st.info("Low scheduled bus frequency for this hour. This does not indicate passenger crowding.")
elif count <= 5:
    st.info("Moderate scheduled bus frequency for this hour. This does not indicate passenger crowding.")
else:
    st.info("High scheduled bus frequency for this hour. This does not indicate passenger crowding.")
if not services.empty:
    st.dataframe(services[["Bus / Route No.", "Departure", "Destination"]], use_container_width=True, hide_index=True)
st.caption("For genuine crowd predictions, connect passenger-count history, bus capacity and live occupancy updates. No occupancy estimate is fabricated here.")
