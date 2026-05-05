# report_generator.py
from pymongo import MongoClient
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json
import os
from datetime import datetime

# -------------------------------------------------
# 🌍 Load environment variables
# -------------------------------------------------
load_dotenv()

# -------------------------------------------------
# ⚙️ MongoDB setup
# -------------------------------------------------
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "network_data"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection1 = db["summaries"]
collection2 = db["data"]

# -------------------------------------------------
# 🤖 Gemini 2.5 Flash Model
# -------------------------------------------------
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)

# -------------------------------------------------
# 🧩 Helper: Convert collections to JSON context
# -------------------------------------------------
def load_collection(coll, limit=None):
    records = list(coll.find())
    if limit:
        records = records[-limit:]
    clean = []
    for r in records:
        r.pop("_id", None)
        clean.append(r)
    return json.dumps(clean, indent=2)

# -------------------------------------------------
# 📊 Generate Full Report
# -------------------------------------------------
def generate_network_report():
    """
    Creates a summarized, human-readable network anomaly and health report
    combining all MongoDB collections.
    """
    summaries = load_collection(collection1)
    data_logs = load_collection(collection2)

    prompt = ChatPromptTemplate.from_template("""
    You are an expert network operations analyst AI.
    The following are MongoDB collections containing anomaly detection and network summaries.

    === COLLECTION: summaries ===
    {summaries}

    === COLLECTION: data ===
    {data_logs}

    Please generate a **comprehensive report** covering:
    - Total records and notable statistics
    - Distribution of health statuses (healthy, unhealthy, degraded)
    - Common causes or issues found in anomalies
    - Average health score trends
    - Frequently occurring protocols or IPs
    - Recommended actions for improvement

    Format the report with clear sections, bullet points, and short paragraphs.
    Use markdown-style headings for readability.
    """)

    chain = prompt | model
    response = chain.invoke({
        "summaries": summaries,
        "data_logs": data_logs
    })

    final_report = f"""
📊 **Network Anomaly and Health Report**
───────────────────────────────────────────
🕒 Generated at: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

{response.content}
    """

    return final_report
