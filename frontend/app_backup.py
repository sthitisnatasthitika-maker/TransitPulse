import folium
from streamlit_folium import st_folium
import streamlit as st
import requests
import pandas as pd

API_URL = "http://127.0.0.1:8000"

from auth import require_login
require_login()
st.set_page_config(
    page_title="TransitPulse",
    page_icon="🚌",
    layout="wide"
)

st.title("🚌 TransitPulse")
st.subheader("Public Transport Intelligence Dashboard")

try:
    response = requests.get(
        f"{API_URL}/health/db",
        timeout=10
    )
    response.raise_for_status()

    st.success("Database connected successfully!")

    tables_response = requests.get(
        f"{API_URL}/tables",
        timeout=10
    )
    tables_response.raise_for_status()

    data = tables_response.json()
    tables = data["tables"]

    col1, col2 = st.columns(2)

    col1.metric("Database Status", "Connected")
    col2.metric("Total Database Tables", data["total_tables"])

    st.divider()

    st.subheader("Database Tables")

    df = pd.DataFrame({
        "Table Name": tables
    })

    # st.dataframe(
    #     df,
    #     use_container_width=True,
    #     hide_index=True
    # )

    st.dataframe(
        df,
        width="stretch",
        hide_index=True
   )
except requests.exceptions.RequestException as e:
    st.error(f"Database connection failed: {e}")
# =====================================
# INTERACTIVE BUS STOP MAP
# =====================================

st.divider()

st.header("🗺️ Interactive Bus Stop Map")

try:
    map_response = requests.get(
        f"{API_URL}/bus-stops",
        timeout=10
    )

    map_response.raise_for_status()

    map_data = map_response.json()

    if isinstance(map_data, dict):
        map_stops = map_data.get("bus_stops", [])
    else:
        map_stops = map_data

    map_df = pd.DataFrame(map_stops)

    if not map_df.empty:

        # Check latitude and longitude
        if {"latitude", "longitude"}.issubset(map_df.columns):

            map_df["latitude"] = pd.to_numeric(
                map_df["latitude"], errors="coerce"
            )

            map_df["longitude"] = pd.to_numeric(
                map_df["longitude"], errors="coerce"
            )

            map_df = map_df.dropna(
                subset=["latitude", "longitude"]
            )

            if not map_df.empty:

                center_lat = map_df["latitude"].mean()
                center_lon = map_df["longitude"].mean()

                bus_map = folium.Map(
                    location=[center_lat, center_lon],
                    zoom_start=12
                )

                for _, stop in map_df.iterrows():

                    name = stop.get(
                        "stop_name", "Unknown Bus Stop"
                    )

                    folium.Marker(
                        location=[
                            stop["latitude"],
                            stop["longitude"]
                        ],
                        popup=str(name),
                        tooltip=str(name),
                        icon=folium.Icon(
                            color="blue",
                            icon="bus",
                            prefix="fa"
                        )
                    ).add_to(bus_map)

                st_folium(
                    bus_map,
                    width=None,
                    height=550
                )

                st.success(
                    f"Showing {len(map_df)} bus stops on map."
                )

            else:
                st.warning("No valid coordinates found.")

        else:
            st.warning(
                "Latitude and longitude columns are missing."
            )

    else:
        st.info("No bus stop data available.")

except requests.exceptions.RequestException as e:
    st.error(f"Map connection failed: {e}")

    # Fetch Bus Stops from Backend
    st.divider()
    st.subheader("🚌 Bus Stops Data")

    stops_response = requests.get(
        f"{API_URL}/bus-stops",
        timeout=10
    )
    stops_response.raise_for_status()

    stops_data = stops_response.json()

    if isinstance(stops_data, dict):
         stops = stops_data.get("bus_stops", [])
    else:
         stops = stops_data

    if stops:
        stops_df = pd.DataFrame(stops)

        # Total bus stops
        st.metric("Total Bus Stops", len(stops_df))

        st.divider()

        # Search bus stops
        st.subheader("🔍 Search Bus Stops")

        search = st.text_input("Search by bus stop name")

        # Filter by operator
        if "operator_name" in stops_df.columns:
            operators = (
                stops_df["operator_name"]
                .dropna()
                .unique()
                .tolist()
            )

            selected_operator = st.selectbox(
                "Filter by Operator",
                ["All"] + sorted(operators)
            )

            if selected_operator != "All":
                stops_df = stops_df[
                    stops_df["operator_name"] == selected_operator
                ]

        # Apply search
        if search and "stop_name" in stops_df.columns:
            stops_df = stops_df[
                stops_df["stop_name"]
                .fillna("")
                .str.contains(search, case=False)
            ]

        # Display filtered results
        st.subheader("🚌 Bus Stops")

        st.metric("Filtered Bus Stops", len(stops_df))

        st.dataframe(
            stops_df,
            width="stretch",
            hide_index=True
        )

    else:
        st.info("No bus stops found in the database.")

except requests.exceptions.RequestException as e:
    st.error(f"Backend connection failed: {e}")

    
