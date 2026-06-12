"""
rag/retrieval.py
----------------
Semantic search over the ChromaDB vector store.
Returns top-k scheme documents most relevant to the user query.
"""

import os
import sys
import pandas as pd
from typing import Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rag.vector_store import get_collection

_CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "scholarships_cleaned.csv")
_df: Optional[pd.DataFrame] = None


def _get_df() -> pd.DataFrame:
    global _df
    if _df is None:
        _df = pd.read_csv(_CSV_PATH).where(
            pd.notna(pd.read_csv(_CSV_PATH)), other=None
        )
    return _df


def retrieve(query: str, top_k: int = 5) -> list[dict]:
    """
    Perform semantic search and return full scheme details for top-k matches.
    Returns a list of scheme dicts with all CSV fields.
    """
    collection = get_collection()

    # Check collection is populated
    if collection.count() == 0:
        return []

    results = collection.query(
        query_texts=[query],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    matched_ids = results["ids"][0]
    df = _get_df()

    schemes = []
    for scheme_id in matched_ids:
        row = df[df["scheme_id"] == scheme_id]
        if not row.empty:
            schemes.append(row.iloc[0].to_dict())

    return schemes
