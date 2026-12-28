
import pandas as pd
from pathlib import Path

# GTFS dataset location
DATA = Path("data/raw/osrtc_gtfs/extracted")

# Load datasets
routes = pd.read_csv(DATA / "routes.txt", dtype=str)
stops = pd.read_csv(DATA / "stops.txt", dtype=str)
trips = pd.read_csv(DATA / "trips.txt", dtype=str)
stop_times = pd.read_csv(DATA / "stop_times.txt", dtype=str)

print("\n========== DATA QUALITY REPORT ==========")

# 1. Missing values
print("\n1. MISSING VALUES")

for name, df in {
    "routes": routes,
    "stops": stops,
    "trips": trips,
    "stop_times": stop_times
}.items():
    print(f"\n{name}:")
    print(df.isnull().sum())

# 2. Duplicate IDs
print("\n2. DUPLICATE IDENTIFIERS")

for name, df, column in [
    ("routes", routes, "route_id"),
    ("stops", stops, "stop_id"),
    ("trips", trips, "trip_id")
]:
    print(name, df[column].duplicated().sum())

# 3. Check relationships
print("\n3. RELATIONSHIP VALIDATION")

print(
    "Trips with unknown route IDs:",
    (~trips["route_id"].isin(routes["route_id"])).sum()
)

print(
    "Stop times with unknown trip IDs:",
    (~stop_times["trip_id"].isin(trips["trip_id"])).sum()
)

print(
    "Stop times with unknown stop IDs:",
    (~stop_times["stop_id"].isin(stops["stop_id"])).sum()
)

# 4. Geographic coordinates
print("\n4. GEOGRAPHIC VALIDATION")

stops["stop_lat"] = pd.to_numeric(
    stops["stop_lat"], errors="coerce"
)

stops["stop_lon"] = pd.to_numeric(
    stops["stop_lon"], errors="coerce"
)

print("Invalid coordinates:",
      (stops["stop_lat"].isna() |
       stops["stop_lon"].isna()).sum())

# Broad Odisha screening bounds, not an official boundary
outside = ~(
    stops["stop_lat"].between(17, 23) &
    stops["stop_lon"].between(81, 88)
)

print("Stops outside broad Odisha screening bounds:",
      outside.sum())

# 5. Route types
print("\n5. ROUTE TYPES")
print(routes["route_type"].value_counts(dropna=False))

print("\n========== INSPECTION COMPLETED ==========")
