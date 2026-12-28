import json
import getpass
from pathlib import Path

import psycopg2
from psycopg2.extras import Json

# Locate the GeoJSON file from the TransitPulse project folder
project_root = Path(__file__).resolve().parent.parent
geojson_path = (
    project_root / "data" / "raw" / "osm"
    / "odisha_osm_bus_stops.geojson"
)

if not geojson_path.exists():
    raise FileNotFoundError(f"GeoJSON file not found: {geojson_path}")

# Read GeoJSON
with geojson_path.open("r", encoding="utf-8") as file:
    geojson_data = json.load(file)

features = geojson_data.get("features", [])
print(f"Features found in GeoJSON: {len(features)}")

# Connect to PostgreSQL
password = getpass.getpass("Enter PostgreSQL password: ")

connection = psycopg2.connect(
    host="localhost",
    port=5432,
    dbname="transitpulse",
    user="postgres",
    password=password
)

inserted = 0
skipped = 0

try:
    with connection:
        with connection.cursor() as cursor:

            # Find the registered OSM data source
            cursor.execute("""
                SELECT source_id
                FROM data_sources
                WHERE source_name = 'OpenStreetMap Odisha'
            """)
            result = cursor.fetchone()

            if result is None:
                raise ValueError("OpenStreetMap Odisha source is missing.")

            source_id = result[0]

            for feature in features:
                properties = feature.get("properties") or {}
                geometry = feature.get("geometry") or {}

                # Our destination table stores Point geometries.
                if geometry.get("type") != "Point":
                    skipped += 1
                    continue

                coordinates = geometry.get("coordinates", [])

                if len(coordinates) < 2:
                    skipped += 1
                    continue

                longitude = float(coordinates[0])
                latitude = float(coordinates[1])

                # OSM feature identifier, e.g. node/123 or relation/456
                osm_id = (
                    properties.get("@id")
                    or feature.get("id")
                )

                if not osm_id:
                    skipped += 1
                    continue

                stop_name = properties.get("name")
                amenity = properties.get("amenity")
                operator_name = properties.get("operator")

                cursor.execute("""
                    INSERT INTO osm_bus_stops (
                        osm_stop_id,
                        stop_name,
                        amenity,
                        operator_name,
                        osm_tags,
                        geom,
                        source_id
                    )
                    VALUES (
                        %s, %s, %s, %s, %s,
                        ST_SetSRID(ST_MakePoint(%s, %s), 4326),
                        %s
                    )
                    ON CONFLICT (osm_stop_id)
                    DO UPDATE SET
                        stop_name = EXCLUDED.stop_name,
                        amenity = EXCLUDED.amenity,
                        operator_name = EXCLUDED.operator_name,
                        osm_tags = EXCLUDED.osm_tags,
                        geom = EXCLUDED.geom,
                        source_id = EXCLUDED.source_id
                """, (
                    str(osm_id),
                    stop_name,
                    amenity,
                    operator_name,
                    Json(properties),
                    longitude,
                    latitude,
                    source_id
                ))

                inserted += 1

    print("\nOSM import completed!")
    print(f"Features processed: {inserted}")
    print(f"Features skipped: {skipped}")

finally:
    connection.close()