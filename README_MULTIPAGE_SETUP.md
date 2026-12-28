# TransitPulse – Passenger features and separate admin portal

This update keeps the existing FastAPI backend, PostgreSQL connection, bus-stop API, map, directory, and GTFS timetable files. Passenger pages are separated from administration tools.

## Passenger-facing changes

- Passenger navigation contains Home, Bus Stop Search, Interactive Map, Bus Stop Directory, Bus Stop Details, Bus Details & Timings, Smart Bus Recommendation, Route Comparison, Passenger Demand Insights, Bus Crowd Activity, and Passenger Feedback.
- Operator Information, Amenities Analysis, Transport Analytics, and Data Export have been removed from the passenger navigation. Their source files are retained under `frontend/admin_tools/` and the functions are available in a separate password-protected admin application.
- Bus Stop Search now has a scheduled-services expander for exact stop-name matches in the GTFS feed. It displays bus/route number, destination, arrival time, and departure time. A stop name that does not match the GTFS feed will be identified rather than showing invented results.
- Raw database table names, schema details, and database connection diagnostics are not shown on the passenger home page.

## The five requested smart features

1. **Smart Bus Recommendation:** ranks direct scheduled journeys using the shortest scheduled journey duration. It is a timetable-based recommendation, not an AI model or live-traffic recommendation.
2. **Intelligent Route Comparison:** compares direct scheduled services by departure, arrival, journey duration, and number of stops. Transfers and fares are not included because the supplied feed does not provide fare data and the current planner does not calculate transfers.
3. **Passenger Demand Insights:** shows scheduled service activity by stop and hour. The feed has no passenger boarding counts, so this is not a passenger-demand forecast.
4. **Bus Crowd Activity:** shows scheduled bus frequency at a stop. The feed has no occupancy, capacity, or passenger-count data, so it does not predict actual crowding.
5. **Passenger Feedback & Complaint Analysis:** accepts passenger feedback, categorizes it with transparent keyword rules, and saves it locally to `data/feedback/passenger_feedback.csv`. It is not a trained AI model and does not automatically send complaints to an operator.

These are honest working starter features using the data supplied. To turn demand/crowd features into real predictions, collect historical boarding counts, vehicle capacity and/or live occupancy. To train complaint AI, collect a consented, labeled complaint dataset and evaluate a classifier before using it operationally.

## Run the passenger application (Windows PowerShell)

Open a terminal in the project root (the folder containing `backend`, `database`, `frontend`, and `requirements.txt`).

1. Activate your existing environment, if you have one:
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
3. Start the API in Terminal 1:
   ```powershell
   python -m uvicorn backend.main:app --reload
   ```
4. Start the passenger app in Terminal 2:
   ```powershell
   python -m streamlit run frontend/app.py
   ```
5. Open the local URL shown by Streamlit (normally `http://localhost:8501`).

## Run the separate admin application

The admin app is not included in the passenger navigation. Configure a password first:

1. Create a `.streamlit` folder in the project root if it does not exist.
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
3. Replace the example password with a strong private password. Do not share this file or commit it to source control.
4. Start the admin app in another terminal:
   ```powershell
   python -m streamlit run frontend/admin_app.py --server.port 8502
   ```
5. Open the admin URL shown by Streamlit (normally `http://localhost:8502`) and sign in.

This simple password gate is suitable only for a local project demonstration. For public deployment, use proper user authentication, HTTPS, role-based authorization, secure complaint storage, and server-side access controls. Keep `.env` and `.streamlit/secrets.toml` private.

## Important data limitations

- Timetable times are scheduled times, not real-time arrival predictions.
- Live vehicle locations, live crowd occupancy, passenger boarding counts, ticket fares, and a labeled complaint dataset are not present in the supplied project files.
- GTFS stop matching in Bus Stop Search currently uses exact normalized stop names. Different spellings between the OSM bus-stop records and GTFS stop records may prevent a match.
- The backend API remains at `http://127.0.0.1:8000`, as in the supplied project.
- Keep your existing `.env` file private. It is not included in this ZIP.
