# TransitPulse login and deployment quick start

## What changed
- Every passenger page now requires Google sign-in (OpenID Connect).
- Sign-out is available in the sidebar.
- The passenger-only navigation and its feature icons are retained; redundant “Open” buttons on the home cards are removed. Admin tools are not exposed.
- The frontend API address can be configured with `TRANSITPULSE_API_URL` (local default: `http://127.0.0.1:8001`).
- The backend accepts a hosted PostgreSQL `DATABASE_URL`.

## Required before public launch
This project cannot be made public until you configure Google OAuth and deploy the API/database.
Do not upload `.env`, `.streamlit/secrets.toml`, passwords, or OAuth secrets to GitHub.

## 1. Google sign-in setup
1. In Google Cloud Console, create/select a project.
2. Configure OAuth consent screen and create an OAuth Client ID of type **Web application**.
3. Add the authorized redirect URI:
   `https://YOUR-APP-NAME.streamlit.app/oauth2callback`
4. Copy the Client ID and Client Secret.
5. In Streamlit Community Cloud app settings -> Secrets, add:
   - `[auth]`
   - `redirect_uri` using the exact URL above
   - a long random `cookie_secret`
   - `client_id`, `client_secret`
   - `server_metadata_url = "https://accounts.google.com/.well-known/openid-configuration"`
   - `TRANSITPULSE_API_URL = "https://YOUR-BACKEND.onrender.com"`

For local testing, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, use
`http://localhost:8501/oauth2callback` as the redirect URI in Google Cloud, and fill in secrets.

## 2. Deploy PostgreSQL and FastAPI backend
1. Create a managed PostgreSQL database (for example, Render PostgreSQL).
2. Copy its **internal** connection string into the backend service environment as `DATABASE_URL`.
3. Deploy the repository's project root as a Render Web Service.
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
6. Set any required data/configuration environment variables. Ensure the database has the schema and imported stop data required by the app.
7. Test `https://YOUR-BACKEND.onrender.com/` and `https://YOUR-BACKEND.onrender.com/docs`.

## 3. Deploy Streamlit frontend
1. Push the project to a GitHub repository (without `.env` or secrets).
2. In Streamlit Community Cloud, create an app from that repository.
3. Main file path: `frontend/app.py`
4. Set the secrets described in section 1, including the deployed API URL.
5. Deploy and test sign-in, each passenger page, bus stop search, and feedback.

## Important
- Google login authenticates users through Google; it does not create a TransitPulse password database.
- Configure OAuth consent-screen publishing/test users appropriately before sharing publicly.
- Feedback is currently written to a local CSV by the app; that is not durable or appropriate for a multi-user public deployment. Replace it with protected database storage before accepting real complaints.
- Confirm the deployed database contains imported bus-stop data and the GTFS files are included in the repository.
- The app is not fully production-ready until the above services, secrets, database import, and end-to-end tests are complete.
