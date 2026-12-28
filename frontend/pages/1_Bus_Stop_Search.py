import streamlit as st
import pandas as pd
from datetime import date
from transitpulse_utils import get_stops, page_intro, add_sidebar_links, stop_title, open_stop, apply_modern_page_style

from transitpulse_features import load_gtfs, departures_for_stop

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
    name_to_ids = {}
    for _, gtfs_stop in gtfs_stops.iterrows():
        key = str(gtfs_stop.get("stop_name", "")).strip().casefold()
        if key:
            name_to_ids.setdefault(key, []).append(gtfs_stop["stop_id"])
except Exception:
    gtfs_data = None
    name_to_ids = {}

for idx, row in filtered.head(100).iterrows():
    name = stop_title(row)
    with st.container(border=True):
        st.subheader(f"📍 {name}")
        details = []
        if pd.notna(row.get("amenity")):
            details.append(str(row.get("amenity")))
        if pd.notna(row.get("operator_name")):
            details.append(str(row.get("operator_name")))
        if details:
            st.caption(" · ".join(details))

        with st.expander("🚌 View scheduled buses for this stop", expanded=bool(query.strip() and len(filtered) == 1)):
            stop_ids = name_to_ids.get(name.strip().casefold(), [])
            if gtfs_data is None:
                st.info("The timetable could not be loaded. Please check that the GTFS files are in data/raw/osrtc_gtfs/extracted/.")
            elif not stop_ids:
                st.info("No exact name match was found for this stop in the supplied bus timetable. Try the Bus Details & Timings page to search the available route timetable.")
            else:
                combined = []
                for stop_id in stop_ids:
                    services = departures_for_stop(stop_id, travel_date, gtfs_data)
                    if not services.empty:
                        combined.append(services)
                if combined:
                    schedule = pd.concat(combined, ignore_index=True).drop_duplicates()
                    st.dataframe(schedule, use_container_width=True, hide_index=True)
                    st.caption("These are scheduled timetable times, not live arrival predictions.")
                else:
                    st.info("No scheduled buses were found for this stop on the selected date.")

        if st.button("View bus stop location and facilities", key=f"search_open_{idx}"):
            open_stop(row)

if len(filtered) > 100:
    st.caption("Showing the first 100 results. Refine your search to narrow the list.")
