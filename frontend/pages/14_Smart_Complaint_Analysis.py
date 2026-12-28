from pathlib import Path
from datetime import datetime, timezone
import csv
import streamlit as st
from transitpulse_utils import add_sidebar_links, page_intro, apply_modern_page_style
from transitpulse_features import categorize_complaint

from auth import require_login
st.set_page_config(page_title="Passenger Feedback | TransitPulse", page_icon="📝", layout="wide")
require_login()

add_sidebar_links()
apply_modern_page_style()
page_intro("📝 Passenger Feedback & Complaint Analysis", "Tell us about a bus service issue so it can be reviewed by the transport team.")
st.info("Complaints are categorized automatically using transparent keyword rules. This is an initial text-classification feature, not a trained AI model. Submissions are saved locally in the project folder; configure secure storage and access controls before public deployment.")
with st.form("passenger_complaint", clear_on_submit=True):
    name = st.text_input("Your name (optional)")
    contact = st.text_input("Contact information (optional)")
    stop_or_route = st.text_input("Bus stop or route number (optional)")
    complaint = st.text_area("Describe the issue", placeholder="Example: The bus was 30 minutes late at the main bus stop.", height=150)
    submitted = st.form_submit_button("Submit feedback", type="primary")
if submitted:
    if len(complaint.strip()) < 10:
        st.error("Please describe the issue in at least 10 characters.")
    else:
        category = categorize_complaint(complaint)
        feedback_dir = Path(__file__).resolve().parents[2] / "data" / "feedback"
        feedback_dir.mkdir(parents=True, exist_ok=True)
        feedback_file = feedback_dir / "passenger_feedback.csv"
        exists = feedback_file.exists()
        with feedback_file.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["submitted_at_utc", "name", "contact", "stop_or_route", "category", "complaint"])
            if not exists:
                writer.writeheader()
            writer.writerow({"submitted_at_utc": datetime.now(timezone.utc).isoformat(), "name": name.strip(), "contact": contact.strip(), "stop_or_route": stop_or_route.strip(), "category": category, "complaint": complaint.strip()})
        st.success("Thank you. Your feedback has been saved for review.")
        st.write(f"**Detected category:** {category}")
st.caption("Avoid entering passwords, payment details or other sensitive personal information. The project currently stores feedback locally and does not send it to a transport operator automatically.")
