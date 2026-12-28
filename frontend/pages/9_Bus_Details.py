# from pathlib import Path
# import pandas as pd
# import streamlit as st
# from transitpulse_utils import page_intro, add_sidebar_links
# from transitpulse_features import format_gtfs_time

# from auth import require_login
# st.set_page_config(page_title="Bus Details | TransitPulse", page_icon="🚌", layout="wide")
# require_login()

# add_sidebar_links()
# page_intro("🚌 Bus Details", "Find bus/route numbers, scheduled timings and the stops along each route.")

# DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "raw" / "osrtc_gtfs" / "extracted"
# required_files = ["routes.txt", "trips.txt", "stop_times.txt", "stops.txt"]
# missing = [name for name in required_files if not (DATA_DIR / name).exists()]
# if missing:
#     st.error("The route timetable files are missing: " + ", ".join(missing))
#     st.info("Keep the extracted GTFS files in data/raw/osrtc_gtfs/extracted/.")
#     st.stop()

# @st.cache_data

# def load_gtfs():
#     routes = pd.read_csv(DATA_DIR / "routes.txt", dtype=str).fillna("")
#     trips = pd.read_csv(DATA_DIR / "trips.txt", dtype=str).fillna("")
#     times = pd.read_csv(DATA_DIR / "stop_times.txt", dtype=str).fillna("")
#     stops = pd.read_csv(DATA_DIR / "stops.txt", dtype=str).fillna("")
#     return routes, trips, times, stops

# routes, trips, times, stops = load_gtfs()

# st.info("Timings below are scheduled times from the OSRTC GTFS files included with this project. This feed is Odisha-wide; it does not prove that every listed service operates only within Bhubaneswar or includes every local bus operator.")

# search = st.text_input("Search by bus/route number or route name", placeholder="Example: Bhubaneswar, CTC, Puri")
# route_label = routes.apply(
#     lambda r: f"{r.get('route_short_name', '')} — {r.get('route_long_name', '')}".strip(" —"), axis=1
# )
# routes = routes.assign(_label=route_label)
# if search.strip():
#     mask = routes["_label"].str.contains(search.strip(), case=False, na=False, regex=False)
#     filtered = routes[mask]
# else:
#     filtered = routes

# if filtered.empty:
#     st.warning("No matching route was found in the included timetable data.")
#     st.stop()

# selected_label = st.selectbox("Select a bus route", filtered["_label"].tolist())
# route = filtered.loc[filtered["_label"] == selected_label].iloc[0]
# route_id = route["route_id"]
# route_trips = trips[trips["route_id"] == route_id].copy()

# st.subheader(selected_label)
# route_no = route.get("route_short_name", "") or "Not provided"
# cols = st.columns(3)
# cols[0].metric("Bus / Route No.", route_no)
# cols[1].metric("Available scheduled trips", len(route_trips))
# cols[2].metric("Service", route.get("route_desc", "") or "Not specified")

# if route_trips.empty:
#     st.warning("No trip timings are available for this route in the included data.")
#     st.stop()

# trip_options = {}
# for _, trip in route_trips.iterrows():
#     trip_id = trip["trip_id"]
#     trip_times = times[times["trip_id"] == trip_id].copy()
#     trip_times["stop_sequence_num"] = pd.to_numeric(trip_times["stop_sequence"], errors="coerce")
#     trip_times = trip_times.sort_values("stop_sequence_num")
#     if trip_times.empty:
#         continue
#     first = trip_times.iloc[0]
#     last = trip_times.iloc[-1]
#     headsign = trip.get("trip_headsign", "") or str(last["stop_id"])
#     label = f"{first['departure_time']} → {last['arrival_time']} | {headsign} | Trip {trip_id}"
#     trip_options[label] = (trip, trip_times)

# if not trip_options:
#     st.warning("No stop-by-stop timetable is available for this route.")
#     st.stop()

# chosen = st.selectbox("Choose a scheduled departure", list(trip_options.keys()))
# trip, trip_times = trip_options[chosen]
# stop_lookup = stops.set_index("stop_id")["stop_name"].to_dict()
# rows = []
# for _, item in trip_times.iterrows():
#     stop_name = stop_lookup.get(item["stop_id"], "Stop name unavailable")
#     rows.append({
#         "Stop": stop_name,
#         "Arrival": format_gtfs_time(item.get("arrival_time", "")),
#         "Departure": format_gtfs_time(item.get("departure_time", "")),
#         "Stop order": int(item["stop_sequence_num"]) if pd.notna(item["stop_sequence_num"]) else "—",
#     })

# st.subheader("Route and bus timings")
# st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
# st.caption("Times are shown as provided in the timetable (24-hour format). Actual arrival may differ due to traffic or service changes.")


import streamlit as st
import pandas as pd
from transitpulse_utils import page_intro, add_sidebar_links, apply_modern_page_style

from auth import require_login
st.set_page_config(page_title="Bus Stop Details | TransitPulse", page_icon="📌", layout="wide")
require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro("📌 Bus Stop Details", "Passenger-friendly information for the selected bus stop.")

record = st.session_state.get("selected_bus_stop")
if not record:
    st.info("No stop has been selected. Open a stop from Search, Map or Directory.")
    st.page_link("pages/1_Bus_Stop_Search.py", label="Go to Bus Stop Search")
    st.page_link("pages/2_Interactive_Map.py", label="Go to Interactive Map")
    st.page_link("pages/3_Bus_Stop_Directory.py", label="Go to Bus Stop Directory")
    st.stop()

row = pd.Series(record)
name = row.get("stop_name")
st.header(str(name) if pd.notna(name) and str(name).strip() else "Unnamed bus stop")
fields = [
    ("Facilities", "amenity"),
    ("Bus operator", "operator_name"),
]
cols = st.columns(2)
for i, (label, key) in enumerate(fields):
    value = row.get(key)
    if pd.notna(value):
        display_value = str(value).replace("_", " ").strip().title() if key == "amenity" else str(value)
        cols[i % 2].metric(label, display_value)
if pd.notna(row.get("latitude")) and pd.notna(row.get("longitude")):
    st.map(pd.DataFrame([{"lat": float(row["latitude"]), "lon": float(row["longitude"])}]), latitude="lat", longitude="lon", zoom=14)
if st.button("Back to Bus Stop Directory"):
    st.switch_page("pages/3_Bus_Stop_Directory.py")
