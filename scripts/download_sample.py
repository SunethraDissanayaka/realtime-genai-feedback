"""Download a small academic sample from Amazon Reviews 2023.

The full dataset is very large, so this script streams only the first N
usable reviews from the All_Beauty configuration and writes a compact CSV.
"""

from pathlib import Path
import csv
import os

from datasets import load_dataset

OUT = Path("sample_data/amazon_reviews_sample.csv")
N = int(os.getenv("SAMPLE_SIZE", "500"))

dataset = load_dataset(
    "McAuley-Lab/Amazon-Reviews-2023",
    "raw_review_All_Beauty",
    split="full",
    streaming=True,
    trust_remote_code=True,
)

OUT.parent.mkdir(parents=True, exist_ok=True)

count = 0
with OUT.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "id", "title", "text", "rating", "product_id",
            "timestamp", "verified_purchase", "helpful_vote"
        ],
    )
    writer.writeheader()

    for row in dataset:
        text = (row.get("text") or "").strip()
        if len(text) < 25:
            continue

        writer.writerow(
            {
                "id": f"{row.get('user_id','user')}-{row.get('timestamp','')}",
                "title": row.get("title") or "",
                "text": text,
                "rating": row.get("rating") or 0,
                "product_id": row.get("parent_asin") or row.get("asin") or "",
                "timestamp": row.get("timestamp") or "",
                "verified_purchase": row.get("verified_purchase"),
                "helpful_vote": row.get("helpful_vote", 0),
            }
        )
        count += 1
        if count >= N:
            break

print(f"Wrote {count} rows to {OUT}")
