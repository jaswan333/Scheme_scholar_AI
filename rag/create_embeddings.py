"""
rag/create_embeddings.py
------------------------
Run this ONCE to build the ChromaDB vector store from scholarships_cleaned.csv.
Creates a persistent chroma_db/ folder in the project root.

Usage:
    python rag/create_embeddings.py
"""

import os
import sys
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rag.vector_store import get_collection

CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "scholarships_cleaned.csv")


def build_document(row: pd.Series) -> str:
    """Combine key fields into one searchable text document per scheme."""
    fields = [
        ("Scheme",        row.get("scheme_name")),
        ("Description",   row.get("description")),
        ("Benefits",      row.get("benefits")),
        ("Eligibility",   row.get("eligibility_criteria")),
        ("Documents",     row.get("required_documents")),
        ("Beneficiaries", row.get("target_beneficiaries")),
        ("Education",     row.get("education_level")),
        ("Category",      row.get("category")),
        ("State",         row.get("state")),
        ("Type",          row.get("scheme_type")),
    ]
    parts = [f"{k}: {v}" for k, v in fields if v and str(v) not in ("nan", "None", "")]
    return "\n".join(parts)


def main():
    df = pd.read_csv(CSV_PATH)
    df = df.where(pd.notna(df), other=None)

    collection = get_collection()

    # Clear existing data before rebuild
    existing = collection.get()
    if existing["ids"]:
        collection.delete(ids=existing["ids"])
        print(f"Cleared {len(existing['ids'])} existing documents.")

    documents, ids, metadatas = [], [], []

    for _, row in df.iterrows():
        scheme_id = str(row.get("scheme_id", ""))
        if not scheme_id or scheme_id == "None":
            continue

        doc = build_document(row)
        documents.append(doc)
        ids.append(scheme_id)
        metadatas.append({
            "scheme_id":   scheme_id,
            "scheme_name": str(row.get("scheme_name", "")),
            "state":       str(row.get("state", "")),
            "category":    str(row.get("category", "")),
            "status":      str(row.get("status", "")),
        })

    # ChromaDB supports batch upsert
    BATCH = 100
    for i in range(0, len(documents), BATCH):
        collection.upsert(
            documents=documents[i:i+BATCH],
            ids=ids[i:i+BATCH],
            metadatas=metadatas[i:i+BATCH],
        )
        print(f"  Embedded {min(i+BATCH, len(documents))}/{len(documents)} schemes...")

    print(f"\nDone! {len(documents)} schemes embedded into ChromaDB.")


if __name__ == "__main__":
    main()
