import argparse
import csv
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from azure.eventhub import EventData, EventHubProducerClient
from dotenv import load_dotenv

load_dotenv()

parser = argparse.ArgumentParser()
parser.add_argument(
    "--file",
    default="sample_data/amazon_reviews_sample.csv",
    help="CSV with id,title,text,rating,product_id,timestamp columns",
)
parser.add_argument("--delay", type=float, default=0.25)
parser.add_argument("--limit", type=int, default=100)
args = parser.parse_args()

connection = os.environ["EVENT_HUB_CONNECTION"]
hub_name = os.getenv("EVENT_HUB_NAME", "feedback-events")

producer = EventHubProducerClient.from_connection_string(
    conn_str=connection,
    eventhub_name=hub_name,
)

def normalize_timestamp(value):
    if value is None or value == "":
        return datetime.now(timezone.utc).isoformat()
    try:
        # Amazon Reviews timestamp is milliseconds since Unix epoch.
        if str(value).isdigit():
            return datetime.fromtimestamp(int(value) / 1000, tz=timezone.utc).isoformat()
    except Exception:
        pass
    return str(value)

with Path(args.file).open(encoding="utf-8") as f, producer:
    reader = csv.DictReader(f)
    for i, row in enumerate(reader, start=1):
        payload = {
            "id": row.get("id") or f"replay-{i}",
            "title": row.get("title") or "Customer review",
            "text": row["text"],
            "rating": float(row.get("rating") or 0),
            "product_id": row.get("product_id") or "unknown",
            "source": "dataset-replay",
            "timestamp": normalize_timestamp(row.get("timestamp")),
        }
        batch = producer.create_batch()
        batch.add(EventData(json.dumps(payload)))
        producer.send_batch(batch)
        print(f"sent {i}: {payload['id']}")
        if i >= args.limit:
            break
        time.sleep(args.delay)
