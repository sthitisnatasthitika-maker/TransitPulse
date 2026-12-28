# from database.connection import test_connection

# if test_connection():
#     print("TransitPulse is ready for Streamlit!")
# else:
#     print("Please check database settings.")

# from database.connection import engine
# from sqlalchemy import inspect

# inspector = inspect(engine)

# tables = inspector.get_table_names()

# print("\n===== TRANSITPULSE DATABASE TABLES =====")

# for table in tables:
#     print(table)

# print("\nTotal tables:", len(tables))

from database.connection import engine
from sqlalchemy import inspect

inspector = inspect(engine)

tables = inspector.get_table_names()

for table in tables:
    print(f"\n===== {table.upper()} =====")

    columns = inspector.get_columns(table)

    for column in columns:
        print(
            column["name"],
            "-",
            column["type"]
        )