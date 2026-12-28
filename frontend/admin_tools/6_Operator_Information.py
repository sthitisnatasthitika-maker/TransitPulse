import streamlit as st
import pandas as pd
from transitpulse_utils import get_stops, page_intro, add_sidebar_links

st.set_page_config(page_title="Operators | TransitPulse", page_icon="🏢", layout="wide")
add_sidebar_links()
page_intro("🏢 Operator Information", "Operators represented in the bus-stop database.")
try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load records: {exc}")
    st.stop()
if "operator_name" not in df.columns:
    st.warning("The API response does not contain operator_name.")
    st.stop()
counts = df["operator_name"].fillna("Unknown").value_counts().rename_axis("Operator").reset_index(name="Bus stops")
st.metric("Operators including Unknown", len(counts))
st.dataframe(counts, use_container_width=True, hide_index=True)
st.bar_chart(counts.set_index("Operator"))
