"""Small reproducible RAG evaluation for the assignment.

Metrics:
1. Retrieval evidence count.
2. Answer relevance (LLM-as-judge, 1-5).
3. Groundedness (LLM-as-judge, 1-5).
4. End-to-end latency.

Use the result together with manual inspection; LLM-as-judge is not a
perfect ground truth and should be reported as an automated proxy.
"""

import csv
import json
import statistics
import time
from pathlib import Path

from src.clients import get_openai_client
from src.rag import answer_question, build_context
from src.settings import settings

QUESTIONS = Path("evaluation/questions.csv")
OUT = Path("evaluation/results.json")

def judge(question: str, answer: str, context: str) -> dict:
    response = get_openai_client().chat.completions.create(
        model=settings.chat_deployment,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {
                "role": "system",
                "content": (
                    "Score the answer using only the supplied context. "
                    "Return JSON with integer relevance 1-5, groundedness 1-5, "
                    "and a short rationale. "
                    "Groundedness=5 means all material claims are supported by context."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question:\n{question}\n\n"
                    f"Answer:\n{answer}\n\n"
                    f"Context:\n{context}"
                ),
            },
        ],
    )
    return json.loads(response.choices[0].message.content)

rows = []
with QUESTIONS.open(encoding="utf-8") as f:
    for item in csv.DictReader(f):
        start = time.perf_counter()
        answer, docs = answer_question(item["question"])
        latency = time.perf_counter() - start
        scores = judge(item["question"], answer, build_context(docs))
        rows.append(
            {
                "question": item["question"],
                "answer": answer,
                "retrieved_documents": len(docs),
                "latency_seconds": round(latency, 3),
                **scores,
            }
        )

summary = {
    "n": len(rows),
    "mean_relevance": statistics.mean(r["relevance"] for r in rows),
    "mean_groundedness": statistics.mean(r["groundedness"] for r in rows),
    "mean_latency_seconds": statistics.mean(r["latency_seconds"] for r in rows),
}

OUT.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
