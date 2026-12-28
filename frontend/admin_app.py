import pandas as pd
import streamlit as st
from transitpulse_utils import get_stops, page_intro

st.set_page_config(page_title="Admin Portal | TransitPulse", page_icon="🔐", layout="wide")
page_intro("🔐 Admin Portal", "Restricted transport-management tools. Passenger pages do not expose database exports or operator analysis.")

try:
    admin_password = st.secrets.get("admin", {}).get("password", "")
except Exception:
    admin_password = ""

if not admin_password:
    st.warning("Admin access is not configured yet. Ask the project administrator to set an admin password in .streamlit/secrets.toml before using this portal.")
    st.code('[admin]\npassword = "replace-with-a-strong-private-password"', language="toml")
    st.stop()

if not st.session_state.get("admin_authenticated", False):
    with st.form("admin_login"):
        password = st.text_input("Admin password", type="password")
        submitted = st.form_submit_button("Sign in", type="primary")
    if submitted:
        if password == admin_password:
            st.session_state["admin_authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password.")
    st.stop()

if st.button("Sign out"):
    st.session_state["admin_authenticated"] = False
    st.rerun()

try:
    df = pd.DataFrame(get_stops())
except Exception as exc:
    st.error(f"Could not load transport records: {exc}")
    st.stop()

operator_tab, amenities_tab, analytics_tab, export_tab = st.tabs([
    "Operator Information", "Amenities Analysis", "Transport Analytics", "Data Export"
])
with operator_tab:
    st.subheader("Operator Information")
    if "operator_name" not in df.columns:
        st.info("Operator information is not present in the current API response.")
    else:
        counts = df["operator_name"].fillna("Unknown").value_counts().rename_axis("Operator").reset_index(name="Bus stops")
        st.dataframe(counts, use_container_width=True, hide_index=True)
        st.bar_chart(counts.set_index("Operator"))
with amenities_tab:
    st.subheader("Amenities Analysis")
    if "amenity" not in df.columns:
        st.info("Amenity information is not present in the current API response.")
    else:
        counts = df["amenity"].fillna("Unknown").value_counts().rename_axis("Amenity").reset_index(name="Bus stops")
        st.dataframe(counts, use_container_width=True, hide_index=True)
        st.bar_chart(counts.set_index("Amenity"))
with analytics_tab:
    st.subheader("Transport Analytics")
    total = len(df)
    named = int(df["stop_name"].notna().sum()) if "stop_name" in df.columns else 0
    a, b, c = st.columns(3)
    a.metric("Bus stops", total)
    b.metric("Named stops", named)
    c.metric("Unnamed stops", total - named)
    if "amenity" in df.columns:
        st.bar_chart(df["amenity"].fillna("Unknown").value_counts())
with export_tab:
    st.subheader("Data Export")
    st.caption("This download contains transport records and is available only to authenticated administrators.")
    filtered = df.copy()
    query = st.text_input("Optional stop-name filter")
    if query and "stop_name" in filtered.columns:
        filtered = filtered[filtered["stop_name"].fillna("").astype(str).str.contains(query, case=False, regex=False)]
    st.metric("Records ready to export", len(filtered))
    st.download_button("Download bus-stop CSV", filtered.to_csv(index=False).encode("utf-8"), "transitpulse_bus_stops.csv", "text/csv", type="primary")
