"""Compare a non-RAG answer with the RAG answer.

This script is intentionally simple: use it to generate evidence for the report,
then perform both automated and manual comparison.
"""

from src.clients import get_openai_client
from src.rag import answer_question
from src.settings import settings

question = input("Question: ").strip()

client = get_openai_client()

baseline = client.chat.completions.create(
    model=settings.chat_deployment,
    temperature=0.2,
    messages=[
        {
            "role": "system",
            "content": (
                "You are a customer feedback analyst. Answer the user's question."
            ),
        },
        {"role": "user", "content": question},
    ],
).choices[0].message.content

rag_answer, docs = answer_question(question)

print("\n===== NON-RAG BASELINE =====\n")
print(baseline)

print("\n===== RAG ANSWER =====\n")
print(rag_answer)

print("\n===== RETRIEVED EVIDENCE =====\n")
for i, doc in enumerate(docs, start=1):
    print(f"R{i}: {doc.get('content','')}\n")
