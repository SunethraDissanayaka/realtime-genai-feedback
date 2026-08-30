from pathlib import Path
import pandas as pd
from datasets import load_dataset

OUTPUT_DIR = Path("sample_data")
OUTPUT_FILE = OUTPUT_DIR / "sample_reviews.csv"

SAMPLE_SIZE = 500

DATA_URL = (
    "https://huggingface.co/datasets/"
    "McAuley-Lab/Amazon-Reviews-2023/"
    "resolve/main/raw/review_categories/All_Beauty.jsonl"
)

print("Loading Amazon Reviews 2023 - All Beauty...")

dataset = load_dataset(
    "json",
    data_files=DATA_URL,
    split="train",
    streaming=True,
)

print(f"Taking first {SAMPLE_SIZE} reviews...")

rows = []

for i, row in enumerate(dataset):
    if i >= SAMPLE_SIZE:
        break

    rows.append(
        {
            "id": f"amazon-{i + 1}",
            "title": row.get("title", ""),
            "text": row.get("text", ""),
            "rating": row.get("rating", None),
            "product_id": row.get("parent_asin", row.get("asin", "")),
            "source": "Amazon Reviews 2023",
            "timestamp": row.get("timestamp", None),
        }
    )

df = pd.DataFrame(rows)

# Remove rows with no review text
df = df[
    df["text"].notna()
    & (df["text"].astype(str).str.strip() != "")
].copy()

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8",
)

print()
print("Download complete.")
print(f"Rows saved: {len(df)}")
print(f"Output: {OUTPUT_FILE}")
print()
print(df.head())