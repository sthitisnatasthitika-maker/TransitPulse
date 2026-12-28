
from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import inspect, text
from database.connection import engine

app = FastAPI(
    title="TransitPulse API",
    description="Public Transport Intelligence Platform",
    version="1.0.0"
)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to TransitPulse API",
        "status": "running"
    }


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "database": "connected",
            "status": "healthy"
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# DATABASE TABLES
# ==========================================

@app.get("/tables")
def get_tables():
    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        return {
            "total_tables": len(tables),
            "tables": tables
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# TABLE COLUMNS
# ==========================================

@app.get("/tables/{table_name}/columns")
def get_table_columns(table_name: str):
    try:
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        if table_name not in tables:
            raise HTTPException(
                status_code=404,
                detail="Table not found"
            )

        columns = inspector.get_columns(table_name)

        return {
            "table": table_name,
            "columns": [
                {
                    "name": col["name"],
                    "type": str(col["type"]),
                    "nullable": col["nullable"]
                }
                for col in columns
            ]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ==========================================
# BUS STOP DATA
# ==========================================

@app.get("/bus-stops")
def get_bus_stops(
    limit: int = Query(default=100, ge=1, le=5000),
    offset: int = Query(default=0, ge=0)
):
    try:
        with engine.connect() as connection:

            # Check whether table exists
            inspector = inspect(engine)

            if "osm_bus_stops" not in inspector.get_table_names():
                raise HTTPException(
                    status_code=404,
                    detail="Bus stops table not found"
                )

            # Get total records
            total = connection.execute(
                text("SELECT COUNT(*) FROM osm_bus_stops")
            ).scalar()

            # Fetch bus stops
            result = connection.execute(
                text("""
                    SELECT *
                    FROM osm_bus_stops
                    LIMIT :limit
                    OFFSET :offset
                """),
                {
                    "limit": limit,
                    "offset": offset
                }
            )

            bus_stops = []

            for row in result:
                stop = dict(row._mapping)

                # Read original OSM tags
                tags = stop.get("osm_tags")

                if not isinstance(tags, dict):
                    tags = {}

                # Recover missing stop name
                if not stop.get("stop_name"):
                    stop["stop_name"] = (
                        tags.get("name")
                        or tags.get("official_name")
                        or tags.get("short_name")
                    )

                # Recover missing amenity
                if not stop.get("amenity"):
                    stop["amenity"] = tags.get("amenity")

                # Recover missing operator
                if not stop.get("operator_name"):
                    stop["operator_name"] = (
                        tags.get("operator")
                        or tags.get("network")
                    )

                bus_stops.append(stop)

        missing_fields = {}

        for field in [
            "stop_name",
            "amenity",
            "operator_name",
            "geom"
        ]:
            missing_fields[field] = sum(
                1 for stop in bus_stops
                if stop.get(field) is None
            )

        return {
            "total_bus_stops": total,
            "returned_records": len(bus_stops),
            "limit": limit,
            "offset": offset,
            "missing_fields": missing_fields,
            "bus_stops": bus_stops
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

           