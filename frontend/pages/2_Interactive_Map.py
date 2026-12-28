import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from transitpulse_utils import get_stops, page_intro, add_sidebar_links, stop_title, apply_modern_page_style

from auth import require_login
st.set_page_config(page_title="Interactive Map | TransitPulse", page_icon="🗺️", layout="wide")
require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro("🗺️ Interactive Bus Stop Map", "Click a map marker to select a stop, then open its detail page.")

try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load map records: {exc}")
    st.stop()
if df.empty:
    st.info("No bus-stop data is available.")
    st.stop()

for col in ["latitude", "longitude"]:
    if col not in df.columns:
        df[col] = None

if "geom" in df.columns:
    for i, geom in df["geom"].items():
        if pd.notna(geom) and (pd.isna(df.at[i, "latitude"]) or pd.isna(df.at[i, "longitude"])):
            try:
                from shapely import wkb
                point = wkb.loads(bytes.fromhex(str(geom)))
                df.at[i, "longitude"] = point.x
                df.at[i, "latitude"] = point.y
            except Exception:
                pass

df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
mapped = df.dropna(subset=["latitude", "longitude"]).copy()
mapped = mapped[mapped["latitude"].between(-90, 90) & mapped["longitude"].between(-180, 180)]
if mapped.empty:
    st.warning("No valid coordinates were found. The map needs latitude/longitude or a readable WKB geometry field.")
    st.stop()

bus_map = folium.Map(
    location=[mapped["latitude"].mean(), mapped["longitude"].mean()],
    zoom_start=12, tiles="OpenStreetMap"
)
for idx, row in mapped.iterrows():
    folium.Marker(
        [float(row["latitude"]), float(row["longitude"])],
        tooltip=stop_title(row),
        popup=folium.Popup(stop_title(row), max_width=300),
        icon=folium.Icon(color="blue", icon="bus", prefix="fa")
    ).add_to(bus_map)

map_result = st_folium(bus_map, height=620, use_container_width=True, returned_objects=["last_object_clicked"])
st.caption(f"Mapped {len(mapped)} of {len(df)} bus-stop records.")

clicked = map_result.get("last_object_clicked") if map_result else None
if clicked and clicked.get("lat") is not None and clicked.get("lng") is not None:
    distances = (mapped["latitude"] - float(clicked["lat"]))**2 + (mapped["longitude"] - float(clicked["lng"]))**2
    selected = mapped.loc[distances.idxmin()]
    st.session_state["selected_bus_stop"] = selected.to_dict()

selected = st.session_state.get("selected_bus_stop")
if selected:
    st.divider()
    st.subheader("Selected bus stop")
    st.write(selected.get("stop_name") or "Unnamed bus stop")
    st.caption(f"OSM ID: {selected.get('osm_stop_id', 'Not available')}")
    if st.button("Open bus stop details", type="primary"):
        st.switch_page("pages/5_Bus_Stop_Details.py")
