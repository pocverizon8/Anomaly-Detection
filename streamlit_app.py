# app.py
import streamlit as st
from pymongo import MongoClient
from chat_agent import analyze_database
from report_generator import generate_network_report
import time

# -----------------------------
# 🎨 Streamlit Page Setup
# -----------------------------
st.set_page_config(page_title="Network Operations Dashboard", layout="wide")

# -----------------------------
# 🧭 Sidebar Navigation
# -----------------------------
st.sidebar.title("📂 Navigation")
page = st.sidebar.radio(
    "Go to:",
    ["🧠 Anomaly Analyst", "💬 Conversational Agent", "📊 Report Generator"]
)
st.sidebar.divider()
st.sidebar.markdown("**💻 Developed by Chandana J**")

# -----------------------------
# ⚙️ MongoDB Connection
# -----------------------------
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "network_data"
COLLECTION = "summaries"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION]

# ===========================================================
# 1️⃣ ANOMALY ANALYST PAGE (same as before)
# ===========================================================
if page == "🧠 Anomaly Analyst":
    st.title("🧠 Real-Time Anomaly Record Stream")

    if "records" not in st.session_state:
        st.session_state.records = []
    if "shown_count" not in st.session_state:
        st.session_state.shown_count = 0
    if "last_id" not in st.session_state:
        st.session_state.last_id = None

    def fetch_records():
        if st.session_state.last_id:
            records = list(collection.find({"_id": {"$gt": st.session_state.last_id}}).sort("_id", 1))
        else:
            records = list(collection.find().sort("_id", 1))
        return records

    def display_record(rec, idx):
        st.markdown(f"### 🧩 Record #{idx}")
        col1, col2, col3 = st.columns(3)
        col1.markdown(f"**Source IP:** `{rec.get('SourceIP','-')}`")
        col2.markdown(f"**Destination IP:** `{rec.get('DestinationIP','-')}`")
        col3.markdown(f"**Protocol:** `{rec.get('Protocol','-')}`")

        col4, col5, col6 = st.columns(3)
        col4.markdown(f"**Health Status:** `{rec.get('HealthStatus','-')}`")
        col5.markdown(f"**Health Score:** `{rec.get('HealthScore','-')}`")
        col6.markdown(f"**Action Taken:** `{rec.get('ActionTaken','-')}`")

        st.markdown(f"📝 **Message:** {rec.get('Message', 'No message.')}")

        c1, c2 = st.columns(2)
        with c1:
            if st.button(f"💡 View Reasons — #{idx}", key=f"reasons_{idx}"):
                reasons = rec.get("Reasons", [])
                if reasons:
                    for r in reasons:
                        st.markdown(f"- {r}")
                else:
                    st.info("No reasons available.")
        with c2:
            if st.button(f"📊 View Report Summary — #{idx}", key=f"summary_{idx}"):
                summary = rec.get("ReportSummary", {})
                st.json(summary if summary else {"info": "No summary found."})
        st.divider()

    new_records = fetch_records()
    if new_records:
        st.session_state.records.extend(new_records)
        st.session_state.last_id = new_records[-1]["_id"]

    for i in range(st.session_state.shown_count):
        if i < len(st.session_state.records):
            display_record(st.session_state.records[i], i + 1)

    if st.session_state.shown_count < len(st.session_state.records):
        idx = st.session_state.shown_count
        display_record(st.session_state.records[idx], idx + 1)
        st.session_state.shown_count += 1
        
        time.sleep(30)
        st.rerun()
    else:
        st.success("✅ All available records displayed. Waiting for new ones...")
        time.sleep(30)
        st.rerun()

# ===========================================================
# 2️⃣ CONVERSATIONAL AGENT PAGE (Full Analysis)
# ===========================================================
elif page == "💬 Conversational Agent":
    st.title("💬 Conversational Agent")
    st.divider()

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    user_input = st.chat_input("Ask about overall performance, patterns, or anomalies...")

    if user_input:
        st.session_state.chat_history.append(("user", user_input))
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Analyzing data..."):
                response = analyze_database(user_input)
                st.session_state.chat_history.append(("assistant", response))
                st.markdown(response)

    for role, msg in st.session_state.chat_history:
        with st.chat_message(role):
            st.markdown(msg)

# ===========================================================
# 3️⃣ REPORT GENERATOR PAGE
# ===========================================================
elif page == "📊 Report Generator":
    from report_generator import generate_network_report

    st.title("📊 Comprehensive Network Report Generator")
    st.markdown("""
    Generate a complete analysis report of all anomalies and network summaries .
    """)

    if "generated_report" not in st.session_state:
        st.session_state.generated_report = None

    st.divider()

    if st.button("🚀 Generate Full Network Report"):
        with st.spinner("Analyzing all data and generating report..."):
            report = generate_network_report()
            st.session_state.generated_report = report

        st.success("✅ Report generated successfully!")

    if st.session_state.generated_report:
        st.text_area("📋 Network Report", st.session_state.generated_report, height=500)
        st.download_button(
            label="💾 Download Report (.txt)",
            data=st.session_state.generated_report.encode("utf-8"),
            file_name="Network_Analysis_Report.txt",
            mime="text/plain"
        )
