# import streamlit as st
# from datetime import date, time
# from transitpulse_utils import add_sidebar_links, page_intro
# from transitpulse_features import load_gtfs, stop_options, build_journey_options

# from auth import require_login
# st.set_page_config(page_title="Smart Bus Recommendation | TransitPulse", page_icon="✨", layout="wide")
# require_login()

# add_sidebar_links()
# page_intro("✨ Smart Bus Recommendation", "Find scheduled buses that can take you from your starting stop to your destination.")
# try:
#     data = load_gtfs()
# except Exception as exc:
#     st.error(f"Could not load the bus timetable: {exc}")
#     st.stop()
# routes, trips, times, stops, calendar = data
# options = stop_options(stops)
# if len(options) < 2:
#     st.warning("The timetable does not contain enough named stops to plan a journey.")
#     st.stop()
# with st.form("recommendation_form"):
#     a, b = st.columns(2)
#     origin_label = a.selectbox("From", list(options))
#     destination_label = b.selectbox("To", list(options), index=1)
#     travel_date = st.date_input("Travel date", value=date.today())
#     depart_after = st.time_input("I want to leave after", value=time(8, 0))
#     submitted = st.form_submit_button("Find recommended buses", type="primary")
# if submitted:
#     if options[origin_label] == options[destination_label]:
#         st.warning("Please choose two different bus stops.")
#     else:
#         results = build_journey_options(options[origin_label], options[destination_label], travel_date, depart_after.hour * 3600 + depart_after.minute * 60, data)
#         if results.empty:
#             st.info("No direct scheduled bus was found for this stop pair after the selected time. This planner currently checks direct services only; it does not yet calculate transfers.")
#         else:
#             best = results.sort_values(["Journey (min)", "_depart_seconds"]).iloc[0]
#             st.success("Recommended option: the shortest scheduled direct journey found.")
#             c1, c2, c3 = st.columns(3)
#             c1.metric("Bus / Route No.", best["Bus / Route No."])
#             c2.metric("Departure", best["Departure"])
#             c3.metric("Journey time", f"{best['Journey (min)']} min")
#             st.dataframe(results[["Bus / Route No.", "Route", "Departure", "Arrival", "Journey (min)", "Stops"]], use_container_width=True, hide_index=True)
#             st.caption("Recommendation uses scheduled GTFS trips, not live traffic or real-time vehicle locations. The included feed is OSRTC timetable data.")


import streamlit as st
from datetime import date, time
import pandas as pd

from auth import require_login
from transitpulse_utils import add_sidebar_links, page_intro, apply_modern_page_style
from transitpulse_features import load_gtfs, stop_options, active_service_ids, format_gtfs_time

st.set_page_config(page_title="Smart Bus Recommendation | TransitPulse", page_icon="✨", layout="wide")
require_login()
add_sidebar_links()
apply_modern_page_style()
page_intro("✨ Smart Bus Recommendation", "Find scheduled direct buses or journeys with one transfer.")

try:
    data = load_gtfs()
except Exception as exc:
    st.error(f"Could not load the bus timetable: {exc}")
    st.stop()

routes, trips, times, stops, calendar = data
options = stop_options(stops)
if len(options) < 2:
    st.warning("The timetable does not contain enough named stops to plan a journey.")
    st.stop()

with st.form("recommendation_form"):
    col1, col2 = st.columns(2)
    origin_label = col1.selectbox("From", list(options))
    destination_label = col2.selectbox("To", list(options), index=1)
    travel_date = st.date_input("Travel date", value=date.today())
    depart_after = st.time_input("I want to leave after", value=time(8, 0))
    max_wait = st.slider("Maximum transfer waiting time (minutes)", 10, 180, 60, 5)
    submitted = st.form_submit_button("Find recommended buses", type="primary")


def find_journeys(origin_id, destination_id, selected_date, after_seconds, data, max_wait_minutes):
    routes, trips, times, stops, calendar = data
    active = active_service_ids(calendar, selected_date)
    active_trips = trips[trips["service_id"].isin(active)].copy()
    if active_trips.empty:
        return pd.DataFrame()
    trip_ids = set(active_trips["trip_id"])
    timetable = times[times["trip_id"].isin(trip_ids)].copy()
    timetable = timetable.sort_values(["trip_id", "stop_sequence_num"])
    trip_info = active_trips.set_index("trip_id").to_dict("index")
    route_info = routes.set_index("route_id").to_dict("index")
    stop_names = stops.set_index("stop_id")["stop_name"].to_dict()
    by_trip = {tid: grp for tid, grp in timetable.groupby("trip_id", sort=False)}
    first_legs = []
    for tid, grp in by_trip.items():
        starts = grp[grp.stop_id == origin_id]
        if starts.empty:
            continue
        start = starts.iloc[0]
        dep = start.departure_seconds
        if pd.isna(dep) or dep < after_seconds:
            continue
        later = grp[(grp.stop_sequence_num > start.stop_sequence_num) & grp.arrival_seconds.notna()]
        for _, end in later.iterrows():
            first_legs.append((tid, end.stop_id, int(dep), int(end.arrival_seconds), int(end.stop_sequence_num-start.stop_sequence_num)))
    results = []
    # Direct journeys
    for tid, grp in by_trip.items():
        starts = grp[grp.stop_id == origin_id]
        ends = grp[grp.stop_id == destination_id]
        if starts.empty or ends.empty:
            continue
        a, b = starts.iloc[0], ends.iloc[-1]
        if a.stop_sequence_num < b.stop_sequence_num and pd.notna(a.departure_seconds) and pd.notna(b.arrival_seconds) and a.departure_seconds >= after_seconds:
            dep, arr = int(a.departure_seconds), int(b.arrival_seconds)
            if arr < dep: arr += 86400
            info = trip_info[tid]; route = route_info.get(info.get("route_id", ""), {})
            results.append({"Journey type":"Direct", "Bus / Route No.":route.get("route_short_name") or info.get("route_id", "—"), "Route":route.get("route_long_name", ""), "Departure":format_gtfs_time(dep), "Arrival":format_gtfs_time(arr), "Journey (min)":round((arr-dep)/60), "Transfer":"None", "_sort":dep})
 # One-transfer journeys, avoiding same-trip connections
        max_wait_seconds = max_wait_minutes * 60
    for tid1, transfer_stop, dep1, arr1, stops1 in first_legs:
        if transfer_stop in (origin_id, destination_id):
            continue
        for tid2, grp2 in by_trip.items():
            if tid2 == tid1:
                continue
            starts2 = grp2[grp2.stop_id == transfer_stop]
            ends2 = grp2[grp2.stop_id == destination_id]
            if starts2.empty or ends2.empty:
                continue
            b, c = starts2.iloc[0], ends2.iloc[-1]
            if b.stop_sequence_num >= c.stop_sequence_num or pd.isna(b.departure_seconds) or pd.isna(c.arrival_seconds):
                continue
            dep2, arr2 = int(b.departure_seconds), int(c.arrival_seconds)
            # Allow timetable times beyond midnight to roll into the next day.
            if dep2 < arr1: dep2 += 86400
            wait = dep2 - arr1
            if wait < 0 or wait > max_wait_seconds: continue
            if arr2 < int(b.departure_seconds): arr2 += 86400
            if arr2 < dep2: arr2 += 86400
            info1, info2 = trip_info[tid1], trip_info[tid2]
            r1 = route_info.get(info1.get("route_id", ""), {})
            r2 = route_info.get(info2.get("route_id", ""), {})
            name1 = r1.get("route_short_name") or info1.get("route_id", "—")
            name2 = r2.get("route_short_name") or info2.get("route_id", "—")
            results.append({"Journey type":"1 transfer", "Bus / Route No.":f"{name1} → {name2}", "Route":f"{r1.get('route_long_name','')} → {r2.get('route_long_name','')}", "Departure":format_gtfs_time(dep1), "Arrival":format_gtfs_time(arr2), "Journey (min)":round((arr2-dep1)/60), "Transfer":stop_names.get(transfer_stop, transfer_stop), "_sort":dep1})
    if not results:
        return pd.DataFrame()
    return pd.DataFrame(results).drop_duplicates(subset=["Journey type","Bus / Route No.","Departure","Arrival","Transfer"]).sort_values(["Journey (min)","_sort"]).reset_index(drop=True)

if submitted:
    origin_id, destination_id = options[origin_label], options[destination_label]
    if origin_id == destination_id:
        st.warning("Please choose two different bus stops.")
    else:
        results = find_journeys(origin_id, destination_id, travel_date, depart_after.hour*3600 + depart_after.minute*60, data, max_wait)
        if results.empty:
            st.info("No direct or one-transfer scheduled journey was found after your selected time. Check another date or departure time. Results depend on the supplied GTFS timetable.")
        else:
            best = results.iloc[0]
            st.success(f"Recommended option: {best['Journey type']} journey.")
            c1, c2, c3 = st.columns(3)
            c1.metric("Bus / Route No.", best["Bus / Route No."])
            c2.metric("Departure", best["Departure"])
            c3.metric("Journey time", f"{best['Journey (min)']} min")
            st.dataframe(results[["Journey type","Bus / Route No.","Route","Departure","Arrival","Journey (min)","Transfer"]], use_container_width=True, hide_index=True)
            st.caption("Recommendations use scheduled GTFS data, not live traffic or real-time vehicle locations. Transfer options are limited to one change of bus.")
