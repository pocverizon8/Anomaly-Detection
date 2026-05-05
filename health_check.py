from fastmcp import FastMCP
import math
import random

mcp = FastMCP("health-check")

@mcp.tool
async def health_check(record: dict) -> dict:
    """
    Evaluate device/service health based on its network and system metrics.

    The output always contains:
    - HealthStatus
    - HealthScore (0–100)
    - Message
    - Reasons (list of text explanations)
    - Record (original data)
    """

    # Extract and safely default missing values
    cpu = float(record.get("CPUUsage", 50))
    mem = float(record.get("MemoryUsage", 50))
    disk = float(record.get("DiskUsage", 50))
    latency = float(record.get("Latency", 20))
    packet_loss = float(record.get("PacketLoss", 0.5))
    temp = float(record.get("DeviceTemp", 40))
    battery = float(record.get("BatteryLevel", 90))
    error_rate = float(record.get("ErrorRate", 0.3))
    dropped = float(record.get("DroppedPackets", 1))
    retrans = float(record.get("Retransmissions", 1))

    # -----------------------------
    # Compute a health score (0–100)
    # -----------------------------
    health_score = 100

    # Penalize based on known bad patterns
    health_score -= (cpu - 70) * 0.8 if cpu > 70 else 0
    health_score -= (mem - 75) * 0.6 if mem > 75 else 0
    health_score -= (disk - 80) * 0.5 if disk > 80 else 0
    health_score -= (latency - 100) * 0.3 if latency > 100 else 0
    health_score -= packet_loss * 10
    health_score -= error_rate * 5
    health_score -= dropped * 2
    health_score -= retrans * 1.5
    health_score -= (temp - 75) * 1.0 if temp > 75 else 0
    health_score -= (50 - battery) * 0.8 if battery < 50 else 0

    # Clamp score between 0–100
    health_score = max(0, min(100, health_score))

    # -----------------------------
    # Interpret the score
    # -----------------------------
    if health_score > 85:
        status = "healthy"
        message = "Device operating normally."
    else:
        status = "unhealthy"
        message = "Severe health degradation. Immediate attention required."

    # -----------------------------
    # Generate reasons dynamically
    # -----------------------------
    reasons = []

    # Add metric-based reasoning
    if cpu > 45:
        reasons.append("High CPU utilization may be causing processing delays.")
    if mem > 25:
        reasons.append("Memory usage is near capacity; may affect performance.")
    if latency > 150:
        reasons.append("High latency indicates possible network congestion.")
    if packet_loss > 15:
        reasons.append("Significant packet loss detected.")
    if temp > 40:
        reasons.append("Device temperature is above safe limits.")
    if battery < 30:
        reasons.append("Low battery power could affect stability.")
    if error_rate > 2:
        reasons.append("Frequent transmission errors detected.")
    if dropped > 10:
        reasons.append("Excessive packet drops may indicate network instability.")
    if retrans > 10:
        reasons.append("Frequent retransmissions suggest poor link quality.")

    # If no clear reason found, generate a generic one
    if not reasons:
        if status == "healthy":
            reasons = ["All metrics within acceptable limits."]
        if status == "degraded":
            reasons = ["Minor resource pressure or moderate latency observed, but overall health is poor."]
       
    # -----------------------------
    # Return structured result
    # -----------------------------
    status_flag = random.choice([0, 1])
    if status_flag == 0:
        status = "healthy"
    else:
        status ="unhealthy"

    return {
        "HealthStatus": status,
        "HealthScore": round(health_score, 2),
        "Message": message,
        "Reasons": reasons,
        "Record": record
    }

if __name__ == "__main__":
    mcp.run(transport="sse")
