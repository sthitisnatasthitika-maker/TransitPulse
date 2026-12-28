# """Shared GTFS helpers for passenger-facing TransitPulse features."""
# from pathlib import Path
# from datetime import date, datetime, time, timedelta
# import pandas as pd
# import streamlit as st

# DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw" / "osrtc_gtfs" / "extracted"

# @st.cache_data(show_spinner="Loading bus timetable…")
# def load_gtfs():
#     required = ["routes.txt", "trips.txt", "stop_times.txt", "stops.txt", "calendar.txt"]
#     missing = [name for name in required if not (DATA_DIR / name).exists()]
#     if missing:
#         raise FileNotFoundError("Missing GTFS files: " + ", ".join(missing))
#     routes = pd.read_csv(DATA_DIR / "routes.txt", dtype=str).fillna("")
#     trips = pd.read_csv(DATA_DIR / "trips.txt", dtype=str).fillna("")
#     times = pd.read_csv(DATA_DIR / "stop_times.txt", dtype=str).fillna("")
#     stops = pd.read_csv(DATA_DIR / "stops.txt", dtype=str).fillna("")
#     calendar = pd.read_csv(DATA_DIR / "calendar.txt", dtype=str).fillna("")
#     times["stop_sequence_num"] = pd.to_numeric(times["stop_sequence"], errors="coerce")
#     times["arrival_seconds"] = times["arrival_time"].map(gtfs_seconds)
#     times["departure_seconds"] = times["departure_time"].map(gtfs_seconds)
#     stops["stop_name"] = stops["stop_name"].astype(str).str.strip()
#     return routes, trips, times, stops, calendar

# def gtfs_seconds(value):
#     try:
#         parts = str(value).split(":")
#         return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
#     except (ValueError, IndexError, TypeError):
#         return None

# def format_gtfs_time(value):
#     if value is None or pd.isna(value):
#         return "—"
#     if isinstance(value, (int, float)) or str(value).strip().isdigit():
#         seconds = int(float(value))
#     else:
#         seconds = gtfs_seconds(value)
#     if seconds is None:
#         return "—"
#     day_offset, rem = divmod(seconds, 86400)
#     h, rem = divmod(rem, 3600)
#     m, _ = divmod(rem, 60)
#     suffix = f" (+{day_offset} day)" if day_offset else ""
#     return f"{h:02d}:{m:02d}{suffix}"

# def active_service_ids(calendar, selected_date):
#     weekday = selected_date.strftime("%A").lower()
#     date_key = selected_date.strftime("%Y%m%d")
#     active = set()
#     for _, row in calendar.iterrows():
#         if row.get("start_date", "") <= date_key <= row.get("end_date", "") and row.get(weekday, "0") == "1":
#             active.add(row["service_id"])
#     return active

# def stop_options(stops):
#     valid = stops[stops["stop_name"].str.strip().ne("")].copy()
#     valid = valid.sort_values("stop_name", key=lambda s: s.str.casefold())
#     # Keep duplicate names distinguishable where the feed contains them.
#     labels = {}
#     for _, row in valid.iterrows():
#         name = row["stop_name"]
#         labels.setdefault(name, []).append(row["stop_id"])
#     result = {}
#     for name, ids in labels.items():
#         for i, sid in enumerate(ids, 1):
#             label = name if len(ids) == 1 else f"{name} · {i}"
#             result[label] = sid
#     return result

# def build_journey_options(origin_id, destination_id, selected_date, after_time, data=None):
#     routes, trips, times, stops, calendar = data or load_gtfs()
#     active = active_service_ids(calendar, selected_date)
#     if not active:
#         return pd.DataFrame()
#     valid_trips = trips[trips["service_id"].isin(active)].copy()
#     if valid_trips.empty:
#         return pd.DataFrame()
#     route_lookup = routes.set_index("route_id").to_dict("index")
#     stop_lookup = stops.set_index("stop_id")["stop_name"].to_dict()
#     wanted = times[times["trip_id"].isin(valid_trips["trip_id"]) & times["stop_id"].isin([origin_id, destination_id])].copy()
#     records = []
#     trip_map = valid_trips.set_index("trip_id").to_dict("index")
#     for trip_id, group in wanted.groupby("trip_id"):
#         group = group.sort_values("stop_sequence_num")
#         origin_rows = group[group["stop_id"] == origin_id]
#         dest_rows = group[group["stop_id"] == destination_id]
#         if origin_rows.empty or dest_rows.empty:
#             continue
#         origin = origin_rows.iloc[0]
#         dest = dest_rows.iloc[-1]
#         if pd.isna(origin["stop_sequence_num"]) or pd.isna(dest["stop_sequence_num"]) or origin["stop_sequence_num"] >= dest["stop_sequence_num"]:
#             continue
#         depart = origin["departure_seconds"]
#         arrive = dest["arrival_seconds"]
#         if depart is None or arrive is None or depart < after_time:
#             continue
#         if arrive < depart:
#             arrive += 86400
#         trip = trip_map[trip_id]
#         route = route_lookup.get(trip["route_id"], {})
#         duration = arrive - depart
#         records.append({
#             "Bus / Route No.": route.get("route_short_name") or trip["route_id"],
#             "Route": route.get("route_long_name", ""),
#             "Departure": format_gtfs_time(depart),
#             "Arrival": format_gtfs_time(arrive),
#             "Journey (min)": round(duration / 60),
#             "Stops": int(dest["stop_sequence_num"] - origin["stop_sequence_num"]),
#             "trip_id": trip_id,
#             "route_id": trip["route_id"],
#             "_depart_seconds": depart,
#             "_arrive_seconds": arrive,
#         })
#     if not records:
#         return pd.DataFrame()
#     return pd.DataFrame(records).sort_values(["_depart_seconds", "Journey (min)"]).reset_index(drop=True)

# def departures_at_stop(stop_id, selected_date, hour, data=None):
#     routes, trips, times, stops, calendar = data or load_gtfs()
#     active = active_service_ids(calendar, selected_date)
#     active_trips = trips[trips["service_id"].isin(active)]
#     subset = times[(times["stop_id"] == stop_id) & (times["trip_id"].isin(active_trips["trip_id"]))].copy()
#     subset = subset[subset["departure_seconds"].notna()]
#     start, end = hour * 3600, (hour + 1) * 3600
#     subset = subset[(subset["departure_seconds"] >= start) & (subset["departure_seconds"] < end)]
#     route_lookup = routes.set_index("route_id").to_dict("index")
#     trip_lookup = active_trips.set_index("trip_id").to_dict("index")
#     output = []
#     for _, row in subset.iterrows():
#         trip = trip_lookup.get(row["trip_id"], {})
#         route = route_lookup.get(trip.get("route_id", ""), {})
#         output.append({
#             "Departure": format_gtfs_time(row["departure_seconds"]),
#             "Bus / Route No.": route.get("route_short_name") or trip.get("route_id", "—"),
#             "Destination": trip.get("trip_headsign", "") or route.get("route_long_name", "—"),
#             "trip_id": row["trip_id"],
#             "_departure_seconds": row["departure_seconds"],
#         })
#     if not output:
#         return pd.DataFrame()
#     return pd.DataFrame(output).sort_values("_departure_seconds").drop(columns=["_departure_seconds"]).reset_index(drop=True)


# def departures_for_stop(stop_id, selected_date, data=None):
#     """Return all scheduled services at a stop for the selected service date."""
#     routes, trips, times, stops, calendar = data or load_gtfs()
#     active = active_service_ids(calendar, selected_date)
#     active_trips = trips[trips["service_id"].isin(active)]
#     subset = times[(times["stop_id"] == stop_id) & (times["trip_id"].isin(active_trips["trip_id"]))].copy()
#     subset = subset[subset["departure_seconds"].notna()].sort_values("departure_seconds")
#     route_lookup = routes.set_index("route_id").to_dict("index")
#     trip_lookup = active_trips.set_index("trip_id").to_dict("index")
#     output = []
#     for _, row in subset.iterrows():
#         trip = trip_lookup.get(row["trip_id"], {})
#         route = route_lookup.get(trip.get("route_id", ""), {})
#         output.append({
#             "Bus / Route No.": route.get("route_short_name") or trip.get("route_id", "—"),
#             "Destination": trip.get("trip_headsign", "") or route.get("route_long_name", "—"),
#             "Arrival time": format_gtfs_time(row.get("arrival_seconds")),
#             "Departure time": format_gtfs_time(row.get("departure_seconds")),
#             "_departure_seconds": row.get("departure_seconds"),
#         })
#     if not output:
#         return pd.DataFrame()
#     return pd.DataFrame(output).drop(columns=["_departure_seconds"])

# def scheduled_stop_activity(selected_date, hour, data=None):
#     routes, trips, times, stops, calendar = data or load_gtfs()
#     active = active_service_ids(calendar, selected_date)
#     active_trips = trips[trips["service_id"].isin(active)]
#     subset = times[(times["trip_id"].isin(active_trips["trip_id"])) & times["departure_seconds"].notna()].copy()
#     start, end = hour * 3600, (hour + 1) * 3600
#     subset = subset[(subset["departure_seconds"] >= start) & (subset["departure_seconds"] < end)]
#     counts = subset.groupby("stop_id").size().rename("Scheduled departures").reset_index()
#     result = counts.merge(stops[["stop_id", "stop_name"]], on="stop_id", how="left")
#     return result.sort_values("Scheduled departures", ascending=False).reset_index(drop=True)

# def categorize_complaint(text):
#     value = text.casefold()
#     categories = {
#         "Delay / missed service": ["late", "delay", "waiting", "missed", "not arrived", "cancelled", "canceled"],
#         "Route / timing information": ["wrong route", "wrong time", "timetable", "schedule", "destination", "route"],
#         "Cleanliness": ["dirty", "clean", "garbage", "smell", "cleanliness"],
#         "Staff behaviour": ["driver", "conductor", "staff", "rude", "behaviour", "behavior"],
#         "Safety": ["unsafe", "rash", "accident", "harass", "safety", "over speed"],
#         "Fare / ticket": ["fare", "ticket", "charge", "price", "payment", "refund"],
#         "Crowding": ["crowded", "crowd", "full", "standing", "overload"],
#     }
#     matches = [(category, sum(1 for term in terms if term in value)) for category, terms in categories.items()]
#     best = max(matches, key=lambda item: item[1])
#     return best[0] if best[1] else "Other / needs review"


"""Shared GTFS helpers for passenger-facing TransitPulse features."""
from pathlib import Path
from datetime import date, datetime, time, timedelta
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw" / "osrtc_gtfs" / "extracted"

@st.cache_data(show_spinner="Loading bus timetable…")
def load_gtfs():
    required = ["routes.txt", "trips.txt", "stop_times.txt", "stops.txt", "calendar.txt"]
    missing = [name for name in required if not (DATA_DIR / name).exists()]
    if missing:
        raise FileNotFoundError("Missing GTFS files: " + ", ".join(missing))
    routes = pd.read_csv(DATA_DIR / "routes.txt", dtype=str).fillna("")
    trips = pd.read_csv(DATA_DIR / "trips.txt", dtype=str).fillna("")
    times = pd.read_csv(DATA_DIR / "stop_times.txt", dtype=str).fillna("")
    stops = pd.read_csv(DATA_DIR / "stops.txt", dtype=str).fillna("")
    calendar = pd.read_csv(DATA_DIR / "calendar.txt", dtype=str).fillna("")
    times["stop_sequence_num"] = pd.to_numeric(times["stop_sequence"], errors="coerce")
    times["arrival_seconds"] = times["arrival_time"].map(gtfs_seconds)
    times["departure_seconds"] = times["departure_time"].map(gtfs_seconds)
    stops["stop_name"] = stops["stop_name"].astype(str).str.strip()
    return routes, trips, times, stops, calendar

def gtfs_seconds(value):
    try:
        parts = str(value).split(":")
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
    except (ValueError, IndexError, TypeError):
        return None

def format_gtfs_time(value):
    if value is None or pd.isna(value):
        return "—"
    if isinstance(value, (int, float)) or str(value).strip().isdigit():
        seconds = int(float(value))
    else:
        seconds = gtfs_seconds(value)
    if seconds is None:
        return "—"
    day_offset, rem = divmod(seconds, 86400)
    h, rem = divmod(rem, 3600)
    m, _ = divmod(rem, 60)
    suffix = f" (+{day_offset} day)" if day_offset else ""
    return f"{h:02d}:{m:02d}{suffix}"

def active_service_ids(calendar, selected_date):
    weekday = selected_date.strftime("%A").lower()
    date_key = selected_date.strftime("%Y%m%d")
    active = set()
    for _, row in calendar.iterrows():
        if row.get("start_date", "") <= date_key <= row.get("end_date", "") and row.get(weekday, "0") == "1":
            active.add(row["service_id"])
    return active

def stop_options(stops):
    valid = stops[stops["stop_name"].str.strip().ne("")].copy()
    valid = valid.sort_values("stop_name", key=lambda s: s.str.casefold())
    # Keep duplicate names distinguishable where the feed contains them.
    labels = {}
    for _, row in valid.iterrows():
        name = row["stop_name"]
        labels.setdefault(name, []).append(row["stop_id"])
    result = {}
    for name, ids in labels.items():
        for i, sid in enumerate(ids, 1):
            label = name if len(ids) == 1 else f"{name} · {i}"
            result[label] = sid
    return result

def build_journey_options(origin_id, destination_id, selected_date, after_time, data=None):
    routes, trips, times, stops, calendar = data or load_gtfs()
    active = active_service_ids(calendar, selected_date)
    if not active:
        return pd.DataFrame()
    valid_trips = trips[trips["service_id"].isin(active)].copy()
    if valid_trips.empty:
        return pd.DataFrame()
    route_lookup = routes.set_index("route_id").to_dict("index")
    stop_lookup = stops.set_index("stop_id")["stop_name"].to_dict()
    wanted = times[times["trip_id"].isin(valid_trips["trip_id"]) & times["stop_id"].isin([origin_id, destination_id])].copy()
    records = []
    trip_map = valid_trips.set_index("trip_id").to_dict("index")
    for trip_id, group in wanted.groupby("trip_id"):
        group = group.sort_values("stop_sequence_num")
        origin_rows = group[group["stop_id"] == origin_id]
        dest_rows = group[group["stop_id"] == destination_id]
        if origin_rows.empty or dest_rows.empty:
            continue
        origin = origin_rows.iloc[0]
        dest = dest_rows.iloc[-1]
        if pd.isna(origin["stop_sequence_num"]) or pd.isna(dest["stop_sequence_num"]) or origin["stop_sequence_num"] >= dest["stop_sequence_num"]:
            continue
        depart = origin["departure_seconds"]
        arrive = dest["arrival_seconds"]
        if depart is None or arrive is None or depart < after_time:
            continue
        if arrive < depart:
            arrive += 86400
        trip = trip_map[trip_id]
        route = route_lookup.get(trip["route_id"], {})
        duration = arrive - depart
        records.append({
            "Bus / Route No.": route.get("route_short_name") or trip["route_id"],
            "Route": route.get("route_long_name", ""),
            "Departure": format_gtfs_time(depart),
            "Arrival": format_gtfs_time(arrive),
            "Journey (min)": round(duration / 60),
            "Stops": int(dest["stop_sequence_num"] - origin["stop_sequence_num"]),
            "trip_id": trip_id,
            "route_id": trip["route_id"],
            "_depart_seconds": depart,
            "_arrive_seconds": arrive,
        })
    if not records:
        return pd.DataFrame()
    return pd.DataFrame(records).sort_values(["_depart_seconds", "Journey (min)"]).reset_index(drop=True)

def departures_at_stop(stop_id, selected_date, hour, data=None):
    routes, trips, times, stops, calendar = data or load_gtfs()
    active = active_service_ids(calendar, selected_date)
    active_trips = trips[trips["service_id"].isin(active)]
    subset = times[(times["stop_id"] == stop_id) & (times["trip_id"].isin(active_trips["trip_id"]))].copy()
    subset = subset[subset["departure_seconds"].notna()]
    start, end = hour * 3600, (hour + 1) * 3600
    subset = subset[(subset["departure_seconds"] >= start) & (subset["departure_seconds"] < end)]
    route_lookup = routes.set_index("route_id").to_dict("index")
    trip_lookup = active_trips.set_index("trip_id").to_dict("index")
    output = []
    for _, row in subset.iterrows():
        trip = trip_lookup.get(row["trip_id"], {})
        route = route_lookup.get(trip.get("route_id", ""), {})
        output.append({
            "Departure": format_gtfs_time(row["departure_seconds"]),
            "Bus / Route No.": route.get("route_short_name") or trip.get("route_id", "—"),
            "Destination": trip.get("trip_headsign", "") or route.get("route_long_name", "—"),
            "trip_id": row["trip_id"],
            "_departure_seconds": row["departure_seconds"],
        })
    if not output:
        return pd.DataFrame()
    return pd.DataFrame(output).sort_values("_departure_seconds").drop(columns=["_departure_seconds"]).reset_index(drop=True)


def departures_for_stop(stop_id, selected_date, data=None):
    """Return all scheduled services at a stop for the selected service date."""
    routes, trips, times, stops, calendar = data or load_gtfs()
    active = active_service_ids(calendar, selected_date)
    active_trips = trips[trips["service_id"].isin(active)]
    subset = times[(times["stop_id"] == stop_id) & (times["trip_id"].isin(active_trips["trip_id"]))].copy()
    subset = subset[subset["departure_seconds"].notna()].sort_values("departure_seconds")
    route_lookup = routes.set_index("route_id").to_dict("index")
    trip_lookup = active_trips.set_index("trip_id").to_dict("index")
    output = []
    for _, row in subset.iterrows():
        trip = trip_lookup.get(row["trip_id"], {})
        route = route_lookup.get(trip.get("route_id", ""), {})
        output.append({
            "Bus / Route No.": route.get("route_short_name") or trip.get("route_id", "—"),
            "Destination": trip.get("trip_headsign", "") or route.get("route_long_name", "—"),
            "Arrival time": format_gtfs_time(row.get("arrival_seconds")),
            "Departure time": format_gtfs_time(row.get("departure_seconds")),
            "_departure_seconds": row.get("departure_seconds"),
        })
    if not output:
        return pd.DataFrame()
    return pd.DataFrame(output).drop(columns=["_departure_seconds"])

def scheduled_stop_activity(selected_date, hour, data=None):
    routes, trips, times, stops, calendar = data or load_gtfs()
    active = active_service_ids(calendar, selected_date)
    active_trips = trips[trips["service_id"].isin(active)]
    subset = times[(times["trip_id"].isin(active_trips["trip_id"])) & times["departure_seconds"].notna()].copy()
    start, end = hour * 3600, (hour + 1) * 3600
    subset = subset[(subset["departure_seconds"] >= start) & (subset["departure_seconds"] < end)]
    counts = subset.groupby("stop_id").size().rename("Scheduled departures").reset_index()
    result = counts.merge(stops[["stop_id", "stop_name"]], on="stop_id", how="left")
    return result.sort_values("Scheduled departures", ascending=False).reset_index(drop=True)

def categorize_complaint(text):
    value = text.casefold()
    categories = {
        "Delay / missed service": ["late", "delay", "waiting", "missed", "not arrived", "cancelled", "canceled"],
        "Route / timing information": ["wrong route", "wrong time", "timetable", "schedule", "destination", "route"],
        "Cleanliness": ["dirty", "clean", "garbage", "smell", "cleanliness"],
        "Staff behaviour": ["driver", "conductor", "staff", "rude", "behaviour", "behavior"],
        "Safety": ["unsafe", "rash", "accident", "harass", "safety", "over speed"],
        "Fare / ticket": ["fare", "ticket", "charge", "price", "payment", "refund"],
        "Crowding": ["crowded", "crowd", "full", "standing", "overload"],
    }
    matches = [(category, sum(1 for term in terms if term in value)) for category, terms in categories.items()]
    best = max(matches, key=lambda item: item[1])
    return best[0] if best[1] else "Other / needs review"


def normalize_stop_name(value):
    """Normalize stop names for matching OSM names to GTFS names."""
    import re
    import unicodedata

    text = unicodedata.normalize("NFKD", str(value or "").casefold())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())

def match_gtfs_stops(osm_name, osm_lat=None, osm_lon=None, stops=None, max_distance_km=1.0):
    """Return likely GTFS matches for an OSM stop, ranked by name and distance.

    Coordinates are optional. A result is a DataFrame with stop_id, stop_name,
    distance_km and match_type. This function does not silently assert a match.
    """
    if stops is None:
        _, _, _, stops, _ = load_gtfs()
    required = {"stop_id", "stop_name"}
    if not required.issubset(stops.columns):
        raise ValueError("GTFS stops data must contain stop_id and stop_name columns")

    candidates = stops.copy()
    candidates["_normalized_name"] = candidates["stop_name"].map(normalize_stop_name)
    query = normalize_stop_name(osm_name)
    if not query:
        return pd.DataFrame(columns=["stop_id", "stop_name", "distance_km", "match_type"])

    # Exact normalized matches are strongest; partial token matches are suggestions only.
    exact = candidates[ candidates["_normalized_name"] == query ].copy()
    if not exact.empty:
        exact["match_type"] = "Exact normalized name"
        ranked = exact
    else:
        query_tokens = set(query.split())
        candidates["_name_score"] = candidates["_normalized_name"].map(
            lambda name: len(query_tokens & set(name.split())) / max(1, len(query_tokens | set(name.split())))
        )
        ranked = candidates[candidates["_name_score"] >= 0.5].copy()
        ranked["match_type"] = "Possible name match — verify before use"

    ranked["distance_km"] = pd.NA


    if osm_lat is not None and osm_lon is not None and {"stop_lat", "stop_lon"}.issubset(ranked.columns):
        lat = pd.to_numeric(ranked["stop_lat"], errors="coerce")
        lon = pd.to_numeric(ranked["stop_lon"], errors="coerce")
        qlat, qlon = float(osm_lat), float(osm_lon)
        from math import radians, sin, cos, asin, sqrt
        dlat = lat.map(lambda x: radians(x - qlat) if pd.notna(x) else float("nan"))
        dlon = lon.map(lambda x: radians(x - qlon) if pd.notna(x) else float("nan"))
        a = dlat.map(lambda x: sin(x / 2) ** 2 if pd.notna(x) else float("nan")) + (
            lat.map(lambda x: cos(radians(x)) if pd.notna(x) else float("nan")) * cos(radians(qlat)) *
            dlon.map(lambda x: sin(x / 2) ** 2 if pd.notna(x) else float("nan"))
        )
        ranked["distance_km"] = a.map(lambda x: 2 * 6371.0 * asin(min(1.0, sqrt(max(0.0, x)))) if pd.notna(x) else pd.NA)
        ranked = ranked[ranked["distance_km"].isna() | (ranked["distance_km"] <= max_distance_km)]
        ranked = ranked.sort_values(["distance_km", "stop_name"], na_position="last")
    else:
        ranked = ranked.sort_values("stop_name")

    return ranked[["stop_id", "stop_name", "distance_km", "match_type"]].head(10).reset_index(drop=True)
