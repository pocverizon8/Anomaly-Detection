# # import asyncio
# # from langchain_mcp_adapters.client import MultiServerMCPClient
# # from langgraph.graph import StateGraph, END
# # from langgraph.prebuilt import create_react_agent
# # from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
# # from dotenv import load_dotenv
# # import os
# # import json
# # import pandas as pd

# # # import your anomaly detection tool
# # from tools import detect_network_batch_anomaly

# # # -----------------------------
# # # Environment setup
# # # -----------------------------
# # load_dotenv()
# # os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")

# # # -----------------------------
# # # 1️⃣ Initialize MCP client
# # # -----------------------------
# # async def setup_mcp():
# #     client = MultiServerMCPClient(
# #         {
# #             "health": {
# #                 "url": "http://localhost:8000/mcp",
# #                 "transport": "streamable_http"
# #             }
# #         }
# #     )
# #     mcp_tools = await client.get_tools()
# #     return client, mcp_tools

# # # -----------------------------
# # # 2️⃣ Define agent nodes
# # # -----------------------------
# # async def anomaly_detection_node(state):
# #     print("\n🧠 Running Anomaly Detection...\n")

# #     df = pd.read_csv("data/network_data.csv", sep=",")
# #     batch = df.iloc[0:10]  # take a batch
# #     batch_json = batch.to_json(orient="records")

# #     result = detect_network_batch_anomaly.run(batch_json)
# #     print("🧠 Anomaly Detection Agent Output:\n", result["summary"])

# #     state["anomaly_result"] = result["summary"]
# #     state["anomaly_data"] = result["anomalies"]  # pass structured data to next node
# #     return state

# # async def health_check_node(state, client, model):
# #     """
# #     Perform health checks for each anomalous device separately using MCP.
# #     """
# #     anomalies = state.get("anomaly_data", [])
# #     print(anomalies)
# #     if not anomalies:
# #         print("✅ No anomalies to check health for.")
# #         return state

# #     mcp_tools = await client.get_tools()
# #     agent = create_react_agent(model, mcp_tools)

# #     all_health_results = []

# #     print(f"\n🔍 Performing health checks for {len(anomalies)} anomalous connections...\n")

# #     for anomaly in anomalies:
# #         source = anomaly.get("SourceIP")
# #         dest = anomaly.get("DestinationIP")
# #         protocol = anomaly.get("Protocol")
# #         src_port = anomaly.get("SourcePort")
# #         dst_port = anomaly.get("DestinationPort")

# #         prompt = (
# #             f"Perform a health check for this device or connection:\n"
# #             f"Source={source}:{src_port}, Destination={dest}:{dst_port}, Protocol={protocol}.\n"
# #             f"If you cannot check connections, check the general service health for the destination location.\n"
# #             f"Return the health status and a short explanation."
# #         )

# #         print(f"➡️ Checking health for {source} → {dest} ({protocol}) ...")
# #         await asyncio.sleep(35)
# #         response = await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]})
# #         result_text = response["messages"][-1].content

# #         # ✅ Fix: handle both string and list content
# #         if isinstance(result_text, list):
# #             result_text = " ".join([m.get("text", "") for m in result_text if "text" in m])
# #         elif not isinstance(result_text, str):
# #             result_text = str(result_text)

# #         print(f"🏥 {source} → {dest}: {result_text}\n")

# #         all_health_results.append({
# #             "SourceIP": source,
# #             "DestinationIP": dest,
# #             "Protocol": protocol,
# #             "HealthResult": result_text.strip()
# #         })

# #     state["health_results"] = all_health_results

# #     combined_summary = "\n".join(
# #         [f"{r['SourceIP']} → {r['DestinationIP']} ({r['Protocol']}): {r['HealthResult']}" for r in all_health_results]
# #     )

# #     print("\n✅ All Health Checks Completed:\n", combined_summary)
# #     state["health_result_summary"] = combined_summary

# #     return state

# # # -----------------------------
# # # ACTION NODES
# # # -----------------------------
# # async def block_service_node(state):
# #     """
# #     Blocks services that are healthy but flagged as anomalous.
# #     """
# #     results = state.get("health_results", [])
# #     print("\n🚫 Blocking healthy services...\n")

# #     blocked = []
# #     for r in results:
# #         dest = r["DestinationIP"]
# #         msg = f"Blocked service at {dest} due to suspicious activity (healthy but anomalous)."
# #         print(msg)
# #         blocked.append(msg)

# #     state["action_result"] = blocked
# #     return state


# # async def restart_service_node(state):
# #     """
# #     Restarts services that are unhealthy or unstable.
# #     """
# #     results = state.get("health_results", [])
# #     print("\n🔁 Restarting unhealthy services...\n")

# #     restarted = []
# #     for r in results:
# #         dest = r["DestinationIP"]
# #         msg = f"Restarted service at {dest} to restore normal operation."
# #         print(msg)
# #         restarted.append(msg)

# #     state["action_result"] = restarted
# #     return state

# # # -----------------------------
# # # 3️⃣ Create and compile LangGraph
# # # -----------------------------
# # async def main():
# #     client, mcp_tools = await setup_mcp()
# #     model = ChatGoogleGenerativeAI(
# #         model="gemini-2.5-pro",
# #         google_api_key=os.getenv("GOOGLE_API_KEY")
# #     )

# #     graph = StateGraph(state_schema=dict)

# #     graph.add_node("detect_anomaly", anomaly_detection_node)

# #     # ✅ FIXED: wrap async node properly
# #     async def health_check_wrapper(state):
# #         return await health_check_node(state, client, model)

# #     graph.add_node("health_check", health_check_wrapper)
# #     graph.add_node("block_service", block_service_node)
# #     graph.add_node("restart_service", restart_service_node)


# #     def health_condition(state):
# #         results = state.get("health_results", [])
# #         healthy = any("good" in r["HealthResult"].lower() or "healthy" in r["HealthResult"].lower()
# #                       for r in results)
# #         return "healthy" if healthy else "unhealthy"
    
    

# #     # Conditional edges
# #     def anomaly_condition(state):
# #         result = state.get("anomaly_result", "")
# #         if "⚠️" in result:
# #             return "anomaly_found"
# #         elif "✅" in result:
# #             return "no_anomaly"
# #         else:
# #             return "unknown"

# #     graph.add_conditional_edges(
# #         "detect_anomaly",
# #         anomaly_condition,
# #         {
# #             "anomaly_found": "health_check",
# #             "no_anomaly": END,
# #             "unknown": END
# #         },
# #     )

# #     graph.add_conditional_edges(
# #         "health_check",
# #         health_condition,
# #         {
# #             "healthy": "block_service",
# #             "unhealthy": "restart_service"
# #         },
# #     )
# #     graph.add_edge("block_service", END)
# #     graph.add_edge("restart_service", END)
# #     graph.set_entry_point("detect_anomaly")

# #     workflow = graph.compile()
# #     final_state = await workflow.ainvoke({})

# #     print("\n✅ Final Workflow State:\n", final_state)



# # # -----------------------------
# # # 4️⃣ Run
# # # -----------------------------
# # if __name__ == "__main__":
# #     asyncio.run(main())


# import asyncio
# from langchain_mcp_adapters.client import MultiServerMCPClient
# from langgraph.graph import StateGraph, END
# from langgraph.prebuilt import create_react_agent
# from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
# from langchain_nvidia_ai_endpoints import ChatNVIDIA
# from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
# import os
# import pandas as pd
# from tools import detect_network_batch_anomaly

# # -----------------------------
# # Environment setup
# # -----------------------------
# load_dotenv()
# os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# # -----------------------------
# # 1️⃣ Initialize MCP client
# # -----------------------------
# async def setup_mcp():
#     client = MultiServerMCPClient(
#         {
#             "health": {
#                 "url": "http://localhost:8000/mcp",
#                 "transport": "streamable_http"
#             }
#         }
#     )
#     mcp_tools = await client.get_tools()
#     return client, mcp_tools


# # -----------------------------
# # 2️⃣ Data Node
# # -----------------------------
# async def data_node(state):
#     """
#     Streams small batches of data from CSV sequentially.
#     """
#     df = pd.read_csv("data/network_data.csv")
#     batch_size = 10
#     batch_index = state.get("batch_index", 0)

#     start = batch_index * batch_size
#     end = start + batch_size
#     batch = df.iloc[start:end]

#     if batch.empty:
#         print("✅ All data processed.\n")
#         state["done"] = True
#         return state

#     state["done"] = False
#     state["current_batch"] = batch
#     state["batch_index"] = batch_index + 1

#     print(f"\n📦 Loaded batch {batch_index + 1}: Rows {start}-{end}")
#     return state


# # -----------------------------
# # 3️⃣ Anomaly Detection Node
# # -----------------------------
# async def anomaly_detection_node(state):
#     print("\n🧠 Running Anomaly Detection...\n")
#     batch = state.get("current_batch")

#     if batch is None or batch.empty:
#         print("⚠️ No data batch found. Skipping anomaly detection.")
#         return state

#     batch_json = batch.to_json(orient="records")
#     result = detect_network_batch_anomaly.run(batch_json)

#     print("🧠 Anomaly Detection Agent Output:\n", result["summary"])
#     state["anomaly_result"] = result["summary"]
#     state["anomaly_data"] = result["anomalies"]
#     return state


# # -----------------------------
# # 4️⃣ Health Check Node
# # -----------------------------
# async def health_check_node(state, client, model):
#     anomalies = state.get("anomaly_data", [])
#     if not anomalies:
#         print("✅ No anomalies to check health for.")
#         return state

#     mcp_tools = await client.get_tools()
#     agent = create_react_agent(model, mcp_tools)

#     all_health_results = []

#     print(f"\n🔍 Performing health checks for {len(anomalies)} anomalous connections...\n")

#     for anomaly in anomalies:
#         source = anomaly.get("SourceIP")
#         dest = anomaly.get("DestinationIP")
#         protocol = anomaly.get("Protocol")
#         src_port = anomaly.get("SourcePort")
#         dst_port = anomaly.get("DestinationPort")

#         prompt = (
#             f"Perform a health check for this device or connection:\n"
#             f"Source={source}:{src_port}, Destination={dest}:{dst_port}, Protocol={protocol}.\n"
#             f"If you cannot check connections, check the general service health for the destination location.\n"
#             f"Return the health status and a short explanation."
#         )

#         print(f"➡️ Checking health for {source} → {dest} ({protocol}) ...")
#         await asyncio.sleep(35)  # prevents hitting Gemini rate limits

#         response = await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]})
#         result_text = response["messages"][-1].content

#         if isinstance(result_text, list):
#             result_text = " ".join([m.get("text", "") for m in result_text if "text" in m])
#         elif not isinstance(result_text, str):
#             result_text = str(result_text)

#         print(f"🏥 {source} → {dest}: {result_text}\n")

#         all_health_results.append({
#             "SourceIP": source,
#             "DestinationIP": dest,
#             "Protocol": protocol,
#             "HealthResult": result_text.strip()
#         })

#     state["health_results"] = all_health_results
#     combined_summary = "\n".join(
#         [f"{r['SourceIP']} → {r['DestinationIP']} ({r['Protocol']}): {r['HealthResult']}"
#          for r in all_health_results]
#     )
#     print("\n✅ All Health Checks Completed:\n", combined_summary)
#     state["health_result_summary"] = combined_summary
#     return state


# # -----------------------------
# # 5️⃣ Action Nodes
# # -----------------------------
# async def block_service_node(state):
#     results = state.get("health_results", [])
#     print("\n🚫 Blocking healthy services...\n")

#     blocked = []
#     for r in results:
#         dest = r["DestinationIP"]
#         msg = f"Blocked service at {dest} (healthy but anomalous)."
#         print(msg)
#         blocked.append(msg)

#     state["blocked_services"] = blocked
#     return state


# async def restart_service_node(state):
#     results = state.get("health_results", [])
#     print("\n🔁 Restarting unhealthy services...\n")

#     restarted = []
#     for r in results:
#         dest = r["DestinationIP"]
#         msg = f"Restarted service at {dest} (unhealthy)."
#         print(msg)
#         restarted.append(msg)

#     state["restarted_services"] = restarted
#     return state


# # -----------------------------
# # 6️⃣ Build Graph
# # -----------------------------
# def build_graph(client, model):
#     graph = StateGraph(state_schema=dict)

#     graph.add_node("load_data", data_node)
#     graph.add_node("detect_anomaly", anomaly_detection_node)

#     async def health_check_wrapper(state):
#         return await health_check_node(state, client, model)

#     graph.add_node("health_check", health_check_wrapper)
#     graph.add_node("block_service", block_service_node)
#     graph.add_node("restart_service", restart_service_node)

#     # Conditional logic for anomaly detection
#     def anomaly_condition(state):
#         result = state.get("anomaly_result", "")
#         if "⚠️" in result:
#             return "anomaly_found"
#         elif "✅" in result:
#             return "no_anomaly"
#         else:
#             return "unknown"

#     def health_condition(state):
#         results = state.get("health_results", [])
#         healthy = any("good" in r["HealthResult"].lower() or "healthy" in r["HealthResult"].lower()
#                       for r in results)
#         return "healthy" if healthy else "unhealthy"

#     # Flow setup
#     graph.add_edge("load_data", "detect_anomaly")

#     graph.add_conditional_edges(
#         "detect_anomaly",
#         anomaly_condition,
#         {"anomaly_found": "health_check", "no_anomaly": "load_data", "unknown": "load_data"}
#     )

#     graph.add_conditional_edges(
#         "health_check",
#         health_condition,
#         {"healthy": "block_service", "unhealthy": "restart_service"}
#     )

#     graph.add_edge("block_service", "load_data")
#     graph.add_edge("restart_service", "load_data")

#     graph.set_entry_point("load_data")
#     return graph.compile()


# # -----------------------------
# # 7️⃣ Main Loop
# # -----------------------------
# async def main():
#     client, mcp_tools = await setup_mcp()
#     model = ChatOpenAI(
#     model="gpt-4o-mini",  # fast + cost-efficient; use "gpt-4-turbo" if you prefer full GPT-4
#     temperature=0.2,
#     openai_api_key=os.getenv("OPENAI_API_KEY")
# )


#     workflow = build_graph(client, model)
#     state = {"batch_index": 0, "done": False}

#     print("\n🚀 Starting Batch Processing...\n")

#     while not state.get("done", False):
#         state = await workflow.ainvoke(state)

#     print("\n🏁 All Batches Processed!")
#     print("🔒 Blocked:", state.get("blocked_services", []))
#     print("🔁 Restarted:", state.get("restarted_services", []))


# if __name__ == "__main__":
#     asyncio.run(main())


import json
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
import pandas as pd
from tools import detect_network_batch_anomaly

# -----------------------------
# Environment setup
# -----------------------------
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY")


# -----------------------------
# 1️⃣ Initialize MCP Client
# -----------------------------
async def setup_mcp():
    client = MultiServerMCPClient(
        {
            "health": {
                "url": "http://localhost:8000/sse",
                "transport": "sse"
            },
            "mongo": {
                "url": "http://localhost:8100/sse",
                "transport": "sse"
            }
        }
    )
    mcp_tools = await client.get_tools()
    return client, mcp_tools

def get_tool_by_name(mcp_tools, tool_name: str):
    """
    Finds a tool by its name (like 'fetch_data' or 'insert_result')
    """
    for tool in mcp_tools:
        if tool.name == tool_name:
            return tool
    raise ValueError(f"❌ Tool '{tool_name}' not found. Available tools: {[t.name for t in mcp_tools]}")


# -----------------------------
# 2️⃣ Node 1 — Fetch + Detect Anomaly
# -----------------------------
async def process_and_detect_anomaly(state, client):
    mcp_tools = await client.get_tools()
    mongo_fetch = get_tool_by_name(mcp_tools, "fetch_data")


    skip = state.get("skip", 0)
    limit = 10

    print(f"\n📦 Fetching batch from MongoDB (skip={skip}, limit={limit})...")
    response = await mongo_fetch.ainvoke({"limit": limit, "skip": skip})

    # 🔧 Fix: convert JSON string to dict
    if isinstance(response, str):
        response = json.loads(response)

    records = response["records"]

    if not records:
        print("✅ All data processed.")
        state["done"] = True
        return state

    df = pd.DataFrame(records)
    batch_json = df.to_json(orient="records")

    print("\n🧠 Running anomaly detection...")
    result = detect_network_batch_anomaly.run(batch_json)
    print("🧠 Anomaly Detection Output:", result["summary"])

    state["anomaly_result"] = result["summary"]
    state["anomaly_data"] = result["anomalies"]
    state["skip"] = skip + limit
    state["done"] = False
    return state


# # -----------------------------
# # 3️⃣ Node 2 — Health Check + Action + Store
# # -----------------------------
# async def healthcheck_and_action(state, client, model):
#     anomalies = state.get("anomaly_data", [])
#     if not anomalies:
#         print("✅ No anomalies to check.")
#         return state

#     mcp_tools = await client.get_tools()
#     agent = create_react_agent(model, mcp_tools)
#     mongo_insert = get_tool_by_name(mcp_tools, "insert_result")


#     all_health_results = []

#     for anomaly in anomalies:
#         src = anomaly.get("SourceIP")
#         dst = anomaly.get("DestinationIP")
#         proto = anomaly.get("Protocol")

#         prompt = f"Check the health for {src} → {dst} ({proto})"
#         print(f"➡️ Performing health check: {prompt}")
#         await asyncio.sleep(10)

#         response = await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]})
#         result_text = response["messages"][-1].content
#         if isinstance(result_text, list):
#             result_text = " ".join([m.get("text", "") for m in result_text if "text" in m])

#         health_result = str(result_text).strip()

#         # Decide action
#         action = "blocked" if "good" in health_result.lower() or "healthy" in health_result.lower() else "restarted"
#         print(f"🏥 {src} → {dst}: {health_result} | Action: {action}")

#         record = {
#             "SourceIP": src,
#             "DestinationIP": dst,
#             "Protocol": proto,
#             "HealthStatus": health_result,
#             "ActionTaken": action,
#         }

#         await mongo_insert.ainvoke({"record": record})
#         all_health_results.append(record)

#     print("\n✅ Stored all results to MongoDB.")
#     state["health_results"] = all_health_results
#     return state

# # -----------------------------
# # 4️⃣ Root Cause Analysis Node
# # -----------------------------
# async def root_cause_agent(state, model):
#     anomalies = state.get("anomaly_data", [])
#     if not anomalies:
#         print("✅ No anomalies to analyze for root cause.")
#         state["root_causes"] = []
#         return state

#     print("\n🧩 Running Root Cause Analysis...\n")

#     causes = []
#     for anomaly in anomalies:
#         src = anomaly.get("SourceIP")
#         dst = anomaly.get("DestinationIP")
#         proto = anomaly.get("Protocol", "Unknown")
#         bytes_sent = anomaly.get("BytesSent", 0)
#         duration = anomaly.get("Duration", 0)

#         # Simple heuristic-based reasoning
#         if bytes_sent > 5000 and proto == "HTTP":
#             reason = "High outgoing HTTP traffic — possible data exfiltration or heavy upload."
#         elif proto == "TCP" and duration < 1:
#             reason = "Short TCP sessions — likely port scanning or handshake failures."
#         elif proto == "UDP" and bytes_sent > 4000:
#             reason = "Heavy UDP packets — possible DNS amplification or stream flooding."
#         else:
#             reason = f"No clear root cause found for {proto} connection."

#         causes.append({
#             "SourceIP": src,
#             "DestinationIP": dst,
#             "Protocol": proto,
#             "Cause": reason
#         })

#     # Optional: ask LLM to refine or summarize the causes
#     cause_summary_prompt = (
#         "You are a network analyst. Summarize these root causes:\n" +
#         json.dumps(causes, indent=2)
#     )
#     response = await model.ainvoke(cause_summary_prompt)
#     summary_text = response.content if hasattr(response, "content") else str(response)

#     print("🧠 Root Cause Summary:\n", summary_text)
#     state["root_causes"] = causes
#     state["root_cause_summary"] = summary_text
#     return state

# # -----------------------------
# # 5️⃣ Report Generator Node
# # -----------------------------
# async def report_generator_agent(state, client):
#     health_results = state.get("health_results", [])
#     print(health_results)
#     causes = state.get("root_causes", [])

#     if not health_results:
#         print("✅ No results available for report.")
#         return state

#     print("\n📝 Generating Batch Report...\n")

#     report_lines = []
#     for res in health_results:
#         src, dst, proto, action = (
#             res["SourceIP"],
#             res["DestinationIP"],
#             res["Protocol"],
#             res["ActionTaken"]
#         )
#         cause_text = next((c["Cause"] for c in causes if c["DestinationIP"] == dst), "Unknown")
#         report_lines.append(f"{src} → {dst} ({proto}): {action} | Cause: {cause_text}")

#     report_text = "\n".join(report_lines)

#     summary = f"""
#     📊 Network Security Batch Report
#     ────────────────────────────────
#     Total Connections Analyzed: {len(health_results)}
#     Blocked: {sum(1 for r in health_results if r['ActionTaken']=='blocked')}
#     Restarted: {sum(1 for r in health_results if r['ActionTaken']=='restarted')}
#     {report_text}
#     """

#     print(summary)

#     # Optionally, store in MongoDB 'reports' collection
#     mcp_tools = await client.get_tools()
#     mongo_insert = get_tool_by_name(mcp_tools, "insert_result")
#     await mongo_insert.ainvoke({"record": {"type": "report", "summary": summary}})

#     state["batch_report"] = summary
#     return state

# -----------------------------
# 3️⃣ Node 2 — Health Check + Action + Store
# -----------------------------
async def healthcheck_and_action(state, client, model):
    anomalies = state.get("anomaly_data", [])
    if not anomalies:
        print("✅ No anomalies to check.")
        return state

    mcp_tools = await client.get_tools()
    health_tool = get_tool_by_name(mcp_tools, "health_check")
    mongo_insert = get_tool_by_name(mcp_tools, "insert_result")

    all_health_results = []

    print(f"\n🔍 Performing health checks for {len(anomalies)} anomalous connections...\n")

    for anomaly in anomalies:
        src = anomaly.get("SourceIP")
        dst = anomaly.get("DestinationIP")
        proto = anomaly.get("Protocol")

        print(f"➡️ Checking health for {src} → {dst} ({proto}) ...")

        # Directly call MCP health_check tool
        response = await health_tool.ainvoke({"record": anomaly})

        # Handle string vs dict return
        if isinstance(response, str):
            import json
            try:
                response = json.loads(response)
            except:
                response = {"HealthStatus": "unknown", "Message": response, "Reasons": []}

        status = response.get("HealthStatus", "unknown")
        score = response.get("HealthScore", "N/A")
        reasons = response.get("Reasons", [])
        message = response.get("Message", "")
        reason_text = "; ".join(reasons) if reasons else "No specific reason."

        # Determine action based on status
        if "healthy" in status.lower():
            action = "blocked"
        # elif "degraded" in status.lower():
        #     action = "monitored"
        else:
            action = "restarted"

        print(f"🏥 {src} → {dst}: {status.upper()} ({score}) | Action: {action}")
        print(f"   ⚙️ Reason: {reason_text}\n")

        record = {
            "SourceIP": src,
            "DestinationIP": dst,
            "Protocol": proto,
            "HealthStatus": status,
            "HealthScore": score,
            "Message": message,
            "Reasons": reasons,
            "ActionTaken": action,
        }

        await mongo_insert.ainvoke({"record": record})
        all_health_results.append(record)

    print("\n✅ All health results stored in MongoDB.\n")
    state["health_results"] = all_health_results
    return state


# -----------------------------
# 4️⃣ Root Cause Analysis Node
# -----------------------------
async def root_cause_agent(state, model):
    anomalies = state.get("anomaly_data", [])
    health_results = state.get("health_results", [])

    if not anomalies:
        print("✅ No anomalies to analyze for root cause.")
        state["root_causes"] = []
        return state

    print("\n🧩 Running Root Cause Analysis with LLM reasoning...\n")

    # Combine anomaly + health context for better reasoning
    reasoning_context = []
    for anomaly, health in zip(anomalies, health_results):
        reasoning_context.append({
            "SourceIP": anomaly.get("SourceIP"),
            "DestinationIP": anomaly.get("DestinationIP"),
            "Protocol": anomaly.get("Protocol"),
            "BytesSent": anomaly.get("BytesSent"),
            "Duration": anomaly.get("Duration"),
            "HealthStatus": health.get("HealthStatus", ""),
            "Reasons": health.get("Reasons", []),
        })

    cause_prompt = f"""
    You are a network analyst AI.
    Given the following anomaly + health analysis data, explain the most likely root cause for each connection.
    Return a short paragraph for each connection, and then a 3-line overall summary.

    {json.dumps(reasoning_context, indent=2)}
    """

    response = await model.ainvoke(cause_prompt)
    summary_text = response.content if hasattr(response, "content") else str(response)

    print("🧠 Root Cause Summary:\n", summary_text)

    state["root_cause_summary"] = summary_text
    return state


# -----------------------------
# 5️⃣ Report Generator Node
# -----------------------------
# async def report_generator_agent(state, client):
#     health_results = state.get("health_results", [])
#     cause_summary = state.get("root_cause_summary", "No root cause analysis available.")

#     if not health_results:
#         print("✅ No results available for report.")
#         return state

#     print("\n📝 Generating Batch Report...\n")

#     report_lines = []
#     for res in health_results:
#         src = res.get("SourceIP")
#         dst = res.get("DestinationIP")
#         proto = res.get("Protocol")
#         status = res.get("HealthStatus")
#         score = res.get("HealthScore")
#         action = res.get("ActionTaken")
#         reason = "; ".join(res.get("Reasons", []))

#         report_lines.append(
#             f"{src} → {dst} ({proto}): {status.upper()} ({score}) | Action: {action} | Reason: {reason}"
#         )

#     report_text = "\n".join(report_lines)
#     summary = f"""
#     📊 Network Security Batch Report
#     ────────────────────────────────
#     Total Connections Analyzed: {len(health_results)}
#     Blocked: {sum(1 for r in health_results if r['ActionTaken']=='blocked')}
#     Restarted: {sum(1 for r in health_results if r['ActionTaken']=='restarted')}
#     Monitored: {sum(1 for r in health_results if r['ActionTaken']=='monitored')}
    
#     {report_text}

#     🧠 Root Cause Summary:
#     {cause_summary}
#     """

#     print(summary)

#     # Optionally, store in MongoDB 'reports' collection
#     # mcp_tools = await client.get_tools()
#     # mongo_insert = get_tool_by_name(mcp_tools, "insert_result")
#     # await mongo_insert.ainvoke({"record": {"type": "report", "summary": summary}})
#     # Attach summary directly to each record and re-insert as one complete document per anomaly
#     combined_records = []
#     for res in state["health_results"]:
#         res["BatchReport"] = summary  # attach the report summary
#         combined_records.append(res)

#     mcp_tools = await client.get_tools()
#     mongo_insert = get_tool_by_name(mcp_tools, "insert_summaries")

#     for record in combined_records:
#         await mongo_insert.ainvoke({"record": record})

#     res["ReportSummary"] = {
#     "TotalConnections": len(health_results),
#     "Blocked": sum(1 for r in health_results if r["ActionTaken"] == "blocked"),
#     "Restarted": sum(1 for r in health_results if r["ActionTaken"] == "restarted"),
#     "Monitored": sum(1 for r in health_results if r["ActionTaken"] == "monitored"),
#     "RootCauseSummary": cause_summary,
#     "DetailedReport": report_text
#     }



#     print(f"✅ Updated {len(combined_records)} anomalies with report summary in 'anomaly_logs'.")


#     state["batch_report"] = summary
#     return state

async def report_generator_agent(state, client):
    health_results = state.get("health_results", [])
    cause_summary = state.get("root_cause_summary", "No root cause analysis available.")

    if not health_results:
        print("✅ No results available for report.")
        return state

    print("\n📝 Generating Batch Report...\n")

    # Build detailed report lines
    report_lines = []
    for res in health_results:
        src = res.get("SourceIP")
        dst = res.get("DestinationIP")
        proto = res.get("Protocol")
        status = res.get("HealthStatus")
        score = res.get("HealthScore")
        action = res.get("ActionTaken")
        reason = "; ".join(res.get("Reasons", []))

        report_lines.append(
            f"{src} → {dst} ({proto}): {status.upper()} ({score}) | Action: {action} | Reason: {reason}"
        )

    # Convert lines to text block
    report_text = "\n".join(report_lines)

    # Create full summary string (for display/logging)
    summary = f"""
    📊 Network Security Batch Report
    ────────────────────────────────
    Total Connections Analyzed: {len(health_results)}
    Blocked: {sum(1 for r in health_results if r['ActionTaken']=='blocked')}
    Restarted: {sum(1 for r in health_results if r['ActionTaken']=='restarted')}
    Monitored: {sum(1 for r in health_results if r['ActionTaken']=='monitored')}
    
    {report_text}

    🧠 Root Cause Summary:
    {cause_summary}
    """

    print(summary)

    # Prepare structured report fields for DB
    summary_fields = {
        "TotalConnections": len(health_results),
        "Blocked": sum(1 for r in health_results if r["ActionTaken"] == "blocked"),
        "Restarted": sum(1 for r in health_results if r["ActionTaken"] == "restarted"),
        "Monitored": sum(1 for r in health_results if r["ActionTaken"] == "monitored"),
        "RootCauseSummary": cause_summary,
        "DetailedReport": report_text
    }

    # Attach structured summary to each anomaly record
    combined_records = []
    for res in health_results:
        res["ReportSummary"] = summary_fields
        combined_records.append(res)

    # Insert into DB via MCP
    mcp_tools = await client.get_tools()
    mongo_insert = get_tool_by_name(mcp_tools, "insert_summaries")

    for record in combined_records:
        await mongo_insert.ainvoke({"record": record})

    print(f"✅ Stored {len(combined_records)} summarized anomaly records in 'health_results' collection.")

    # Update state for next nodes (if any)
    state["batch_report"] = summary
    return state



# -----------------------------
# 4️⃣ Build Graph
# -----------------------------
def build_graph(client, model):
    graph = StateGraph(state_schema=dict)

    async def process_wrapper(state):
        return await process_and_detect_anomaly(state, client)

    async def health_wrapper(state):
        return await healthcheck_and_action(state, client, model)

    async def cause_wrapper(state):
        return await root_cause_agent(state, model)

    async def report_wrapper(state):
        return await report_generator_agent(state, client)

    graph.add_node("process_and_detect_anomaly", process_wrapper)
    graph.add_node("healthcheck_and_action", health_wrapper)
    graph.add_node("root_cause_agent", cause_wrapper)
    graph.add_node("report_generator_agent", report_wrapper)

    # Flow: process → health → cause → report
    graph.add_edge("process_and_detect_anomaly", "healthcheck_and_action")
    graph.add_edge("healthcheck_and_action", "root_cause_agent")
    graph.add_edge("root_cause_agent", "report_generator_agent")

    graph.set_entry_point("process_and_detect_anomaly")
    return graph.compile()



# -----------------------------
# 5️⃣ Main Loop
# -----------------------------
async def main():
    client, mcp_tools = await setup_mcp()
    model = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.2)

    workflow = build_graph(client, model)
    state = {"skip": 0, "done": False}

    print("\n🚀 Starting MongoDB-MCP Workflow...\n")
    while not state.get("done", False):
        state = await workflow.ainvoke(state)

    print("\n🏁 All Batches Processed!")
    print("✅ Results saved in MongoDB 'health_results' collection.")


if __name__ == "__main__":
    asyncio.run(main())
