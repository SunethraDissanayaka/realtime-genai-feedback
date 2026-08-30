import json
from datetime import datetime, timezone
from uuid import uuid4

from azure.eventhub import EventData, EventHubProducerClient

from .settings import settings

def publish_feedback(
    text: str,
    rating: float,
    title: str = "",
    product_id: str = "live-demo",
    source: str = "streamlit",
) -> str:
    event_id = str(uuid4())
    payload = {
        "id": event_id,
        "title": title or "Live customer feedback",
        "text": text,
        "rating": float(rating),
        "product_id": product_id,
        "source": source,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    producer = EventHubProducerClient.from_connection_string(
        conn_str=settings.eventhub_connection,
        eventhub_name=settings.eventhub_name,
    )
    with producer:
        batch = producer.create_batch()
        batch.add(EventData(json.dumps(payload)))
        producer.send_batch(batch)
    return event_id
