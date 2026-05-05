# network_anomaly_tool.py
import pandas as pd
import io
import numpy as np
from sklearn.ensemble import IsolationForest
from langchain.tools import tool

@tool("detect_network_batch_anomaly", return_direct=True)
def detect_network_batch_anomaly(batch_json: str) -> dict:
    """
    Detect anomalies in a batch of network traffic data using Isolation Forest.

    Returns:
        dict: {
            "summary": str,
            "anomalies": list of dicts
        }
    """
    try:
        batch_df = pd.read_json(io.StringIO(batch_json))

        # Encode protocol as numeric
        batch_df["Protocol_encoded"] = batch_df["Protocol"].astype("category").cat.codes
        numeric_cols = batch_df.select_dtypes(include=[np.number]).columns.tolist()

        if len(batch_df) < 10:
            return {"summary": f"⏳ Batch too small ({len(batch_df)} rows). Waiting for more data.", "anomalies": []}

        iso = IsolationForest(contamination=0.05, random_state=42)
        preds = iso.fit_predict(batch_df[numeric_cols])
        batch_df["AnomalyFlag"] = preds
        anomalies = batch_df[batch_df["AnomalyFlag"] == -1]

        if anomalies.empty:
            return {"summary": "✅ No anomalies detected in this batch.", "anomalies": []}

        anomaly_records = anomalies[
            ["SourceIP", "DestinationIP", "SourcePort", "DestinationPort", "Protocol"]
        ].to_dict(orient="records")

        summary = (
            f"⚠️ Detected {len(anomaly_records)} anomalies in this batch."
        )
        return {"summary": summary, "anomalies": anomaly_records}

    except Exception as e:
        return {"summary": f"❌ Error: {str(e)}", "anomalies": []}
