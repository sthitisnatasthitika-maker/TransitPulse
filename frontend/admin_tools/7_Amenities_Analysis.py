import streamlit as st
import pandas as pd
from transitpulse_utils import get_stops, page_intro, add_sidebar_links

st.set_page_config(page_title="Amenities | TransitPulse", page_icon="🧩", layout="wide")
add_sidebar_links()
page_intro("🧩 Amenities Analysis", "Explore amenity categories recorded for bus stops.")
try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load records: {exc}")
    st.stop()
if "amenity" not in df.columns:
    st.warning("The API response does not contain amenity.")
    st.stop()
counts = df["amenity"].fillna("Unknown").value_counts().rename_axis("Amenity").reset_index(name="Bus stops")
st.dataframe(counts, use_container_width=True, hide_index=True)
st.bar_chart(counts.set_index("Amenity"))
