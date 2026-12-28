import streamlit as st
import pandas as pd
from transitpulse_utils import get_stops, page_intro, add_sidebar_links, stop_title, open_stop, apply_modern_page_style

from auth import require_login
st.set_page_config(page_title="Bus Stop Directory | TransitPulse", page_icon="📍", layout="wide")
require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro("📍 Bus Stop Directory", "Browse all bus stops and open an individual record.")
try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load bus stops: {exc}")
    st.stop()
if df.empty:
    st.info("No bus stops found.")
    st.stop()

left, right = st.columns(2)
query = left.text_input("Search stop name or ID")
if "operator_name" in df.columns:
    ops = ["All"] + sorted(df["operator_name"].dropna().astype(str).unique().tolist())
    op = right.selectbox("Operator", ops)
    if op != "All":
        df = df[df["operator_name"].astype(str) == op]
if query:
    mask = pd.Series(False, index=df.index)
    for col in ["stop_name", "osm_stop_id"]:
        if col in df.columns:
            mask |= df[col].fillna("").astype(str).str.contains(query, case=False, regex=False)
    df = df[mask]

st.metric("Bus stops", len(df))
cols = [c for c in ["osm_stop_id", "stop_name", "amenity", "operator_name"] if c in df.columns]
st.dataframe(df[cols], use_container_width=True, hide_index=True)
st.subheader("Open a bus stop")
for idx, row in df.head(120).iterrows():
    a, b = st.columns([5, 1])
    a.write(stop_title(row))
    if b.button("Open", key=f"dir_open_{idx}"):
        open_stop(row)
if len(df) > 120:
    st.caption("Showing first 120 clickable records below. Use the filters to narrow the list.")
