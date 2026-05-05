# mongo_mcp_tools.py
from fastmcp import FastMCP
from pymongo import MongoClient

mcp = FastMCP("mongo-db")

# 🧩 Connect to local MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["network_data"]
logs_collection = db["data"]
results_collection = db["health_results"]
summaries_collection = db["summaries"]



@mcp.tool
async def fetch_data(limit: int = 10, skip: int = 0) -> dict:
    """
    Fetches network log records from MongoDB in small batches.
    """
    cursor = logs_collection.find().skip(skip).limit(limit)
    data = list(cursor)
    for d in data:
        d["_id"] = str(d["_id"])
    return {"records": data, "count": len(data)}


@mcp.tool
async def insert_result(record: dict) -> str:
    """
    Inserts a result document (anomaly + health info) into MongoDB.
    """
    results_collection.insert_one(record)
    return "✅ Record inserted successfully."


@mcp.tool
async def insert_summaries(record: dict) -> str:
    """
    Inserts a result document (anomaly + health info) into MongoDB.
    """
    summaries_collection.insert_one(record)
    return "✅ Record inserted successfully."


@mcp.tool
async def update_status(filter_query: dict, update_values: dict) -> str:
    """
    Updates documents in MongoDB (for marking processed rows, etc.)
    """
    result = logs_collection.update_many(filter_query, {"$set": update_values})
    return f"✅ Updated {result.modified_count} records."


if __name__ == "__main__":
    mcp.run(transport="sse",port=8100)
