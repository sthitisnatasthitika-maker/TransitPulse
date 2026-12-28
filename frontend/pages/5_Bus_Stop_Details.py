# import streamlit as st
# import pandas as pd
# from transitpulse_utils import page_intro, add_sidebar_links

# from auth import require_login
# st.set_page_config(page_title="Bus Stop Details | TransitPulse", page_icon="📌", layout="wide")
# require_login()

# add_sidebar_links()
# page_intro("📌 Bus Stop Details", "Passenger-friendly information for the selected bus stop.")

# record = st.session_state.get("selected_bus_stop")
# if not record:
#     st.info("No stop has been selected. Open a stop from Search, Map or Directory.")
#     st.page_link("pages/1_Bus_Stop_Search.py", label="Go to Bus Stop Search")
#     st.page_link("pages/2_Interactive_Map.py", label="Go to Interactive Map")
#     st.page_link("pages/3_Bus_Stop_Directory.py", label="Go to Bus Stop Directory")
#     st.stop()

# row = pd.Series(record)
# name = row.get("stop_name")
# st.header(str(name) if pd.notna(name) and str(name).strip() else "Unnamed bus stop")
# fields = [
#     ("Facilities", "amenity"),
#     ("Bus operator", "operator_name"),
# ]
# cols = st.columns(2)
# for i, (label, key) in enumerate(fields):
#     value = row.get(key)
#     if pd.notna(value):
#         cols[i % 2].metric(label, str(value))
# if pd.notna(row.get("latitude")) and pd.notna(row.get("longitude")):
#     st.map(pd.DataFrame([{"lat": float(row["latitude"]), "lon": float(row["longitude"])}]), latitude="lat", longitude="lon", zoom=14)
# if st.button("Back to Bus Stop Directory"):
#     st.switch_page("pages/3_Bus_Stop_Directory.py")


import streamlit as st
import pandas as pd
from datetime import date
from transitpulse_utils import get_stops, page_intro, add_sidebar_links, stop_title, open_stop, apply_modern_page_style
from transitpulse_features import load_gtfs, departures_for_stop, match_gtfs_stops

from auth import require_login
st.set_page_config(page_title="Bus Stop Search | TransitPulse", page_icon="🔎", layout="wide")
require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro("🔎 Bus Stop Search", "Search for a bus stop and see the scheduled buses serving that stop.")
try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load bus stops: {exc}")
    st.stop()
if df.empty:
    st.info("No bus-stop records were returned.")
    st.stop()

query = st.text_input("Search by bus stop name", placeholder="Example: Bhubaneswar, Puri, Cuttack")
travel_date = st.date_input("Travel date", value=date.today())
filtered = df.copy()
search_columns = [c for c in ["stop_name", "osm_stop_id"] if c in filtered.columns]
if query.strip():
    mask = pd.Series(False, index=filtered.index)
    for col in search_columns:
        mask |= filtered[col].fillna("").astype(str).str.contains(query.strip(), case=False, regex=False)
    filtered = filtered[mask]

st.metric("Matching bus stops", len(filtered))
if filtered.empty:
    st.info("No matching bus stops. Try another spelling or a nearby town name.")
    st.stop()

try:
    gtfs_data = load_gtfs()
    _, _, _, gtfs_stops, _ = gtfs_data
except Exception as exc:
    gtfs_data = None
    gtfs_stops = None
    st.warning(f"Timetable data could not be loaded: {exc}")

for idx, row in filtered.head(100).iterrows():
    name = stop_title(row)
    with st.container(border=True):
        st.subheader(f"📍 {name}")
        details = []
        if pd.notna(row.get("amenity")):
            details.append(str(row.get("amenity")).replace("_", " ").title())
        if pd.notna(row.get("operator_name")):
            details.append(str(row.get("operator_name")))
        if details:
            st.caption(" · ".join(details))

        with st.expander("🚌 View scheduled buses for this stop", expanded=bool(query.strip() and len(filtered) == 1)):
            if gtfs_data is None:
                st.info("The timetable could not be loaded. Check that the GTFS files are in data/raw/osrtc_gtfs/extracted/.")
            else:
                lat = row.get("stop_lat", row.get("lat", row.get("latitude")))
                lon = row.get("stop_lon", row.get("lon", row.get("longitude")))
                lat = pd.to_numeric(pd.Series([lat]), errors="coerce").iloc[0]
                lon = pd.to_numeric(pd.Series([lon]), errors="coerce").iloc[0]
                matches = match_gtfs_stops(
                    name,
                    osm_lat=lat if pd.notna(lat) else None,
                    osm_lon=lon if pd.notna(lon) else None,
                    stops=gtfs_stops,
                )
                if matches.empty:
                    st.info("No likely timetable match was found for this stop. Try searching by the town or a nearby stop name.")
                else:
                    st.caption("Possible timetable matches are shown below. Check the stop name and distance before relying on the schedule.")
                    st.dataframe(matches, use_container_width=True, hide_index=True)
                    combined = []
                    for _, match in matches.iterrows():
                        services = departures_for_stop(match["stop_id"], travel_date, gtfs_data)
                        if not services.empty:
                            services = services.copy()
                            services.insert(0, "Matched timetable stop", match["stop_name"])
                            combined.append(services)
                    if combined:
                        schedule = pd.concat(combined, ignore_index=True).drop_duplicates()
                        st.dataframe(schedule, use_container_width=True, hide_index=True)
                        st.caption("These are scheduled timetable times, not live arrival predictions.")
                    else:
                        st.info("Likely stop matches were found, but no scheduled buses serve them on the selected date.")

        if st.button("View bus stop location and facilities", key=f"search_open_{idx}"):
            open_stop(row)

if len(filtered) > 100:
    st.caption("Showing the first 100 results. Refine your search to narrow the list.")