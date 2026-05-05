from pymongo import MongoClient
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json
import os

# -------------------------------------------------
# 🌍 Load Environment Variables
# -------------------------------------------------

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# -------------------------------------------------
# ⚙️ MongoDB Connection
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
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.3)

# -------------------------------------------------
# 🧩 Helper: Convert collections to compact JSON context
# -------------------------------------------------
def load_collection_data(coll, limit=100):
    """Fetch last N records and simplify."""
    records = list(coll.find().sort("_id", -1).limit(limit))
    simplified = []
    for r in records:
        simplified.append({
            k: v for k, v in r.items() 
            if k not in ["_id"]  # remove Mongo IDs for readability
        })
    return json.dumps(simplified, indent=2)


# -------------------------------------------------
# 🧠 Gemini Agent: Full Database Analysis (No querying)
# -------------------------------------------------
def analyze_database(user_query: str) -> str:

    # ✅ Step 1: Load both collections
    summaries_context = load_collection_data(collection1, limit=100)
    data_context = load_collection_data(collection2, limit=100)

    # ✅ Step 2: Build the reasoning prompt
    prompt = ChatPromptTemplate.from_template("""
    You are a senior network operations analyst AI.
    You are analyzing two MongoDB collections from the database **network_data**.

    === COLLECTION: summaries ===
    {collection1}

    === COLLECTION: data ===
    {collection2}

    Analyze all available information and answer the user's question below.
    Focus on:
    - Frequency of actions (blocked, restarted, monitored)
    - Health trends and score changes
    - Common protocols, IPs, or root causes
    - Any correlated insights or patterns you detect

    Be concise, insightful, and structured. Use bullet points for clarity.

    User's question:
    {user_query}
    """)

    # ✅ Step 3: Run the model
    chain = prompt | model
    response = chain.invoke({
        "collection1": summaries_context,
        "collection2": data_context,
        "user_query": user_query,
    })

    return response.content
