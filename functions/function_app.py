import json
import logging
import os
from datetime import datetime, timezone

import azure.functions as func
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.storage.blob import BlobServiceClient
from openai import OpenAI

app = func.FunctionApp()

def openai_client():
    return OpenAI(
        base_url=f"{os.environ['AZURE_OPENAI_ENDPOINT'].rstrip('/')}/openai/v1/",
        api_key=os.environ["AZURE_OPENAI_API_KEY"],
    )

def search_client():
    return SearchClient(
        endpoint=os.environ["AZURE_SEARCH_ENDPOINT"],
        index_name=os.getenv("AZURE_SEARCH_INDEX", "feedback-index"),
        credential=AzureKeyCredential(os.environ["AZURE_SEARCH_KEY"]),
    )

def blob_service():
    return BlobServiceClient.from_connection_string(
        os.environ["AZURE_STORAGE_CONNECTION_STRING"]
    )

def ensure_containers():
    service = blob_service()
    for name in [
        os.getenv("RAW_CONTAINER", "raw-feedback"),
        os.getenv("PROCESSED_CONTAINER", "processed-feedback"),
    ]:
        try:
            service.create_container(name)
        except Exception:
            pass

def write_blob(container: str, name: str, payload: dict):
    service = blob_service()
    client = service.get_blob_client(container=container, blob=name)
    client.upload_blob(
        json.dumps(payload, ensure_ascii=False, indent=2),
        overwrite=True,
        content_type="application/json",
    )

def enrich_feedback(text: str) -> dict:
    client = openai_client()
    response = client.chat.completions.create(
        model=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT"],
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Classify customer feedback. Return strict JSON with: "
                    "sentiment (positive|neutral|negative), "
                    "topic (quality|delivery|price|packaging|service|usability|other), "
                    "summary (max 25 words)."
                ),
            },
            {"role": "user", "content": text},
        ],
    )
    return json.loads(response.choices[0].message.content)

def embed(text: str) -> list[float]:
    result = openai_client().embeddings.create(
        model=os.environ["AZURE_OPENAI_EMBEDDING_DEPLOYMENT"],
        input=text,
        dimensions=int(os.getenv("EMBEDDING_DIMENSIONS", "1536")),
    )
    return result.data[0].embedding

@app.function_name(name="ProcessFeedbackEvent")
@app.event_hub_message_trigger(
    arg_name="event",
    event_hub_name="%EVENT_HUB_NAME%",
    connection="EVENT_HUB_CONNECTION",
)
def process_feedback(event: func.EventHubEvent):
    ensure_containers()

    payload = json.loads(event.get_body().decode("utf-8"))
    event_id = str(payload.get("id") or event.sequence_number)
    text = str(payload.get("text") or "").strip()

    if not text:
        logging.warning("Skipping empty feedback event %s", event_id)
        return

    if not payload.get("timestamp"):
        payload["timestamp"] = datetime.now(timezone.utc).isoformat()

    raw_container = os.getenv("RAW_CONTAINER", "raw-feedback")
    processed_container = os.getenv("PROCESSED_CONTAINER", "processed-feedback")
    day = payload["timestamp"][:10]
    raw_path = f"{day}/{event_id}.json"
    write_blob(raw_container, raw_path, payload)

    enrichment = enrich_feedback(text)
    processed = {
        **payload,
        "sentiment": enrichment["sentiment"],
        "topic": enrichment["topic"],
        "summary": enrichment["summary"],
    }

    processed_path = f"{day}/{event_id}.json"
    write_blob(processed_container, processed_path, processed)

    search_doc = {
        "id": event_id,
        "title": processed.get("title") or "Customer feedback",
        "content": text,
        "rating": float(processed.get("rating") or 0),
        "sentiment": processed["sentiment"],
        "topic": processed["topic"],
        "product_id": str(processed.get("product_id") or "unknown"),
        "timestamp": processed["timestamp"],
        "content_vector": embed(text),
    }

    result = search_client().upload_documents(documents=[search_doc])
    if not result[0].succeeded:
        raise RuntimeError(result[0].error_message)

    logging.info(
        "Processed feedback %s | sentiment=%s | topic=%s",
        event_id,
        processed["sentiment"],
        processed["topic"],
    )
