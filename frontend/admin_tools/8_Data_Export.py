import streamlit as st
import pandas as pd
from transitpulse_utils import get_stops, page_intro, add_sidebar_links

st.set_page_config(page_title="Data Export | TransitPulse", page_icon="⬇️", layout="wide")
add_sidebar_links()
page_intro("⬇️ Data Export", "Filter your existing bus-stop records and download a CSV.")
try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load records: {exc}")
    st.stop()
if df.empty:
    st.info("No records are available to export.")
    st.stop()
filtered = df.copy()
if "operator_name" in filtered.columns:
    operators = ["All"] + sorted(filtered["operator_name"].dropna().astype(str).unique().tolist())
    operator = st.selectbox("Filter by operator", operators)
    if operator != "All":
        filtered = filtered[filtered["operator_name"].astype(str) == operator]
query = st.text_input("Optional stop-name filter")
if query and "stop_name" in filtered.columns:
    filtered = filtered[filtered["stop_name"].fillna("").astype(str).str.contains(query, case=False, regex=False)]
st.metric("Records ready to export", len(filtered))
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.download_button("Download filtered CSV", filtered.to_csv(index=False).encode("utf-8"), "transitpulse_bus_stops.csv", "text/csv", type="primary")
