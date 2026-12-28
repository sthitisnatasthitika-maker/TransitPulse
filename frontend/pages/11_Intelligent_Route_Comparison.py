# import streamlit as st
# from datetime import date, time
# from transitpulse_utils import add_sidebar_links, page_intro
# from transitpulse_features import load_gtfs, stop_options, build_journey_options

# from auth import require_login
# st.set_page_config(page_title="Route Comparison | TransitPulse", page_icon="⚖️", layout="wide")
# require_login()

# add_sidebar_links()
# page_intro("⚖️ Intelligent Route Comparison", "Compare scheduled direct bus options by departure, journey time and number of stops.")
# try:
#     data = load_gtfs()
# except Exception as exc:
#     st.error(f"Could not load the bus timetable: {exc}")
#     st.stop()
# routes, trips, times, stops, calendar = data
# options = stop_options(stops)
# with st.form("route_compare_form"):
#     c1, c2 = st.columns(2)
#     origin = c1.selectbox("Starting stop", list(options), key="compare_origin")
#     destination = c2.selectbox("Destination stop", list(options), index=min(1, len(options)-1), key="compare_destination")
#     travel_date = st.date_input("Travel date", value=date.today(), key="compare_date")
#     after = st.time_input("Depart after", value=time(6, 0), key="compare_time")
#     go = st.form_submit_button("Compare routes", type="primary")
# if go:
#     if options[origin] == options[destination]:
#         st.warning("Choose two different stops.")
#     else:
#         results = build_journey_options(options[origin], options[destination], travel_date, after.hour*3600+after.minute*60, data)
#         if results.empty:
#             st.info("No direct scheduled services match this journey and time. Transfer journeys are not included yet.")
#         else:
#             st.subheader(f"{len(results)} scheduled option(s) found")
#             fastest = results.loc[results["Journey (min)"].idxmin()]
#             earliest = results.loc[results["_depart_seconds"].idxmin()]
#             x, y = st.columns(2)
#             x.metric("Fastest journey", f"{fastest['Journey (min)']} min", f"Route {fastest['Bus / Route No.']}")
#             y.metric("Earliest departure", earliest["Departure"], f"Route {earliest['Bus / Route No.']}")
#             st.dataframe(results[["Bus / Route No.", "Route", "Departure", "Arrival", "Journey (min)", "Stops"]], use_container_width=True, hide_index=True)
#             st.caption("Comparison is based on scheduled stop times and stop order. Fare data, live traffic and transfer options are not present in the supplied feed.")


import streamlit as st
from datetime import date, time
from transitpulse_utils import add_sidebar_links, page_intro, apply_modern_page_style
from transitpulse_features import load_gtfs, stop_options, build_journey_options

from auth import require_login
st.set_page_config(page_title="Route Comparison | TransitPulse", page_icon="⚖️", layout="wide")
require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro("⚖️ Intelligent Route Comparison", "Compare scheduled direct and one-transfer journeys by departure, duration and stops.")
try:
    data = load_gtfs()
except Exception as exc:
    st.error(f"Could not load the bus timetable: {exc}")
    st.stop()
routes, trips, times, stops, calendar = data
options = stop_options(stops)
with st.form("route_compare_form"):
    c1, c2 = st.columns(2)
    origin = c1.selectbox("Starting stop", list(options), key="compare_origin")
    destination = c2.selectbox("Destination stop", list(options), index=min(1, len(options)-1), key="compare_destination")
    travel_date = st.date_input("Travel date", value=date.today(), key="compare_date")
    after = st.time_input("Depart after", value=time(6, 0), key="compare_time")
    go = st.form_submit_button("Compare routes", type="primary")
if go:
    if options[origin] == options[destination]:
        st.warning("Choose two different stops.")
    else:
        results = build_journey_options(options[origin], options[destination], travel_date, after.hour*3600+after.minute*60, data)
        if results.empty:
            st.info("No scheduled direct or one-transfer service matches this journey and time. Try another departure time or stop pair.")
        else:
            st.subheader(f"{len(results)} scheduled option(s) found")
            fastest = results.loc[results["Journey (min)"].idxmin()]
            earliest = results.loc[results["_depart_seconds"].idxmin()]
            x, y = st.columns(2)
            x.metric("Fastest journey", f"{fastest['Journey (min)']} min", f"Route {fastest['Bus / Route No.']}")
            y.metric("Earliest departure", earliest["Departure"], f"Route {earliest['Bus / Route No.']}")
            st.dataframe(results[["Journey type", "Bus / Route No.", "Transfer at", "Route", "Departure", "Arrival", "Journey (min)", "Stops"]], use_container_width=True, hide_index=True)
            st.caption("Comparison uses scheduled stop times and stop order. Transfers are limited to one connection with a 5–90 minute wait. Fare and live traffic data are unavailable.")
