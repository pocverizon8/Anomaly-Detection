import pandas as pd
import numpy as np
import random

# -----------------------------
# Configuration
# -----------------------------
NUM_ROWS = 50            # total rows to generate
ANOMALY_RATIO = 0.2      # 20% anomalous
OUTPUT_FILE = "data/networkdata.csv"

# -----------------------------
# Helper functions
# -----------------------------
def random_ip():
    """Generate a random IPv4 address."""
    return f"{random.randint(10, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(1, 254)}"

def random_protocol():
    return random.choice(["TCP", "UDP", "ICMP", "HTTP", "HTTPS", "SSH"])

def bounded_normal(mean, sd, low, high):
    """Generate a clipped normal value."""
    return float(np.clip(np.random.normal(mean, sd), low, high))

# -----------------------------
# Record generators
# -----------------------------
def generate_normal_record():
    """Normal network/device record."""
    return {
        # --- network session info ---
        "SourceIP": random_ip(),
        "DestinationIP": random_ip(),
        "SourcePort": random.randint(1024, 65535),
        "DestinationPort": random.choice([80, 443, 22, 53, 8080, 25, random.randint(1024, 65535)]),
        "Protocol": random_protocol(),
        "BytesSent": abs(np.random.normal(5000, 2000)),
        "BytesReceived": abs(np.random.normal(4000, 1500)),
        "PacketsSent": abs(np.random.normal(50, 20)),
        "PacketsReceived": abs(np.random.normal(40, 15)),
        "Duration": abs(np.random.normal(2, 0.8)),  # seconds

        # --- device & network health metrics ---
        "CPUUsage": bounded_normal(45, 15, 5, 90),          # %
        "MemoryUsage": bounded_normal(55, 20, 10, 95),      # %
        "DiskUsage": bounded_normal(60, 25, 5, 95),         # %
        "DeviceTemp": bounded_normal(45, 10, 25, 85),       # °C
        "BatteryLevel": bounded_normal(90, 10, 50, 100),    # %
        "Latency": bounded_normal(20, 10, 1, 150),          # ms
        "PacketLoss": bounded_normal(0.5, 0.3, 0, 3),       # %
        "Jitter": bounded_normal(2, 1, 0, 10),              # ms
        "ErrorRate": bounded_normal(0.5, 0.4, 0, 3),        # %
        "DroppedPackets": abs(np.random.normal(1, 0.5)),
        "Retransmissions": abs(np.random.normal(1, 0.5)),
        "FailedLogins": random.randint(0, 1),
        "FirewallAlerts": random.randint(0, 1),
        "PortScanDetected": random.choice([0]*9 + [1])      # mostly 0
    }

def generate_anomalous_record():
    """Generate abnormal traffic and stressed device metrics."""
    record = generate_normal_record()
    anomaly_type = random.choice(["network_spike", "device_overload", "network_loss", "security_breach"])

    if anomaly_type == "network_spike":
        record["BytesSent"] *= random.uniform(10, 30)
        record["BytesReceived"] *= random.uniform(10, 30)
        record["Latency"] = random.uniform(100, 500)
        record["PacketLoss"] = random.uniform(5, 20)
        record["ErrorRate"] = random.uniform(5, 15)

    elif anomaly_type == "device_overload":
        record["CPUUsage"] = random.uniform(90, 100)
        record["MemoryUsage"] = random.uniform(90, 100)
        record["DiskUsage"] = random.uniform(90, 100)
        record["DeviceTemp"] = random.uniform(80, 100)
        record["BatteryLevel"] = random.uniform(5, 25)

    elif anomaly_type == "network_loss":
        record["PacketLoss"] = random.uniform(10, 50)
        record["DroppedPackets"] = random.uniform(20, 100)
        record["Retransmissions"] = random.uniform(10, 30)
        record["Latency"] = random.uniform(150, 400)
        record["ErrorRate"] = random.uniform(5, 10)

    elif anomaly_type == "security_breach":
        record["FailedLogins"] = random.randint(5, 10)
        record["FirewallAlerts"] = 1
        record["PortScanDetected"] = 1
        record["CPUUsage"] = random.uniform(70, 95)
        record["BytesSent"] *= random.uniform(5, 20)
        record["BytesReceived"] *= random.uniform(5, 20)

    record["AnomalyType"] = anomaly_type
    return record

# -----------------------------
# Dataset generation
# -----------------------------
num_anomalies = int(NUM_ROWS * ANOMALY_RATIO)
num_normals = NUM_ROWS - num_anomalies

data = [generate_normal_record() for _ in range(num_normals)] + \
       [generate_anomalous_record() for _ in range(num_anomalies)]
random.shuffle(data)

df = pd.DataFrame(data)

# Round numeric columns
numeric_cols = df.select_dtypes(include=[np.number]).columns
df[numeric_cols] = df[numeric_cols].round(2)

# Save to CSV
df.to_csv(OUTPUT_FILE, index=False)
print(f"✅ Synthetic dataset generated: '{OUTPUT_FILE}'")
print(f"   Total rows: {NUM_ROWS} | Anomalies: {num_anomalies}")
