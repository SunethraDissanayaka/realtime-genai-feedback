from typing import Dict, List, Tuple

from azure.search.documents.models import VectorizedQuery

from .clients import get_openai_client, get_search_client
from .settings import settings

SYSTEM_PROMPT = """You are an evidence-grounded customer feedback analyst.
Use only the retrieved customer feedback supplied in CONTEXT.
If the evidence is insufficient, say that the available feedback does not support a confident answer.
Separate observations from recommendations.
Never invent product facts, customer counts, or trends that are not present in the context.
Cite evidence using [R1], [R2], ... labels exactly as supplied."""

def embed(text: str) -> List[float]:
    client = get_openai_client()
    result = client.embeddings.create(
        model=settings.embedding_deployment,
        input=text,
        dimensions=settings.embedding_dimensions,
    )
    return result.data[0].embedding

def retrieve(query: str, top_k: int | None = None) -> List[Dict]:
    top_k = top_k or settings.top_k
    vector = embed(query)
    vector_query = VectorizedQuery(
        vector=vector,
        k_nearest_neighbors=top_k,
        fields="content_vector",
    )
    results = get_search_client().search(
        search_text=query,
        vector_queries=[vector_query],
        select=[
            "id", "title", "content", "rating", "sentiment", "topic",
            "product_id", "timestamp"
        ],
        top=top_k,
    )
    return [dict(r) for r in results]

def build_context(docs: List[Dict]) -> str:
    blocks = []
    for i, doc in enumerate(docs, start=1):
        blocks.append(
            f"[R{i}]\n"
            f"Title: {doc.get('title', '')}\n"
            f"Rating: {doc.get('rating', '')}\n"
            f"Sentiment: {doc.get('sentiment', '')}\n"
            f"Topic: {doc.get('topic', '')}\n"
            f"Feedback: {doc.get('content', '')}"
        )
    return "\n\n".join(blocks)

def answer_question(query: str) -> Tuple[str, List[Dict]]:
    docs = retrieve(query)
    context = build_context(docs)

    client = get_openai_client()
    response = client.chat.completions.create(
        model=settings.chat_deployment,
        temperature=0.2,
        max_tokens=500,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"QUESTION:\n{query}\n\n"
                    f"CONTEXT:\n{context}\n\n"
                    "Provide a concise analytical answer. End with a short 'Evidence used' line."
                ),
            },
        ],
    )
    return response.choices[0].message.content, docs

def generate_customer_reply(review_text: str, rating: float | None = None) -> str:
    client = get_openai_client()
    response = client.chat.completions.create(
        model=settings.chat_deployment,
        temperature=0.4,
        messages=[
            {
                "role": "system",
                "content": (
                    "Write a polite, concise customer-service reply to the review. "
                    "Do not promise refunds, compensation, delivery dates, or actions not confirmed. "
                    "Acknowledge the customer's experience and propose a safe next step."
                ),
            },
            {
                "role": "user",
                "content": f"Rating: {rating}\nReview: {review_text}",
            },
        ],
    )
    return response.choices[0].message.content
