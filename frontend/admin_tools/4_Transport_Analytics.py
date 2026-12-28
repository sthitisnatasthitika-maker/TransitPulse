import streamlit as st
import pandas as pd
from transitpulse_utils import get_stops, page_intro, add_sidebar_links

st.set_page_config(page_title="Transport Analytics | TransitPulse", page_icon="📊", layout="wide")
add_sidebar_links()
page_intro("📊 Transport Analytics", "Summary charts calculated from the current bus-stop API records.")
try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load analytics data: {exc}")
    st.stop()

total = len(df)
named = int(df["stop_name"].notna().sum()) if "stop_name" in df.columns else 0
unnamed = total - named
operators = int(df["operator_name"].nunique()) if "operator_name" in df.columns else 0
a, b, c, d = st.columns(4)
a.metric("Total bus stops", total)
b.metric("Named stops", named)
c.metric("Unnamed stops", unnamed)
d.metric("Distinct operators", operators)

if "amenity" in df.columns:
    st.subheader("Bus stops by amenity")
    st.bar_chart(df["amenity"].fillna("Unknown").value_counts())
if "operator_name" in df.columns:
    st.subheader("Bus stops by operator")
    st.bar_chart(df["operator_name"].fillna("Unknown").value_counts().head(15))
st.subheader("Bus stop name analysis")
st.bar_chart(pd.Series({"Named stops": named, "Unnamed stops": unnamed}))
