"""
Similarity Engine using TF-IDF + Cosine Similarity for duplicate and historical incident detection.
Compares input ticket text against historical database records above a configurable threshold.
"""

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Any, Tuple
from app.database import get_all_tickets


class SimilarityEngine:

    def __init__(self, threshold: float = 0.70):
        self.threshold = threshold

    def find_similar_tickets(
        self,
        title: str,
        description: str,
        exclude_ticket_id: str = None,
        db_path: str = None,
        top_n: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Compute Cosine Similarity between input ticket and existing tickets in SQLite.
        Returns list of similar tickets above threshold sorted by similarity percentage.
        """
        # Fetch all historical tickets
        if db_path:
            df = get_all_tickets(db_path=db_path)
        else:
            df = get_all_tickets()

        if df.empty:
            return []

        # Filter out self if existing ticket
        if exclude_ticket_id:
            df = df[df["ticket_id"] != exclude_ticket_id].copy()

        if df.empty:
            return []

        # Prepare corpus
        historical_texts = (df["title"].fillna("") + " " + df["description"].fillna("")).tolist()
        new_text = f"{title} {description}".strip()

        corpus = [new_text] + historical_texts

        # Vectorize using TF-IDF
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
        try:
            tfidf_matrix = vectorizer.fit_transform(corpus)
        except Exception:
            return []

        # Calculate cosine similarity between query (index 0) and historical items (index 1..)
        cosine_sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

        results = []
        df_records = df.to_dict(orient="records")

        for idx, score in enumerate(cosine_sim):
            similarity_pct = float(score)
            if similarity_pct >= (self.threshold - 0.20):  # Return candidate matches near or above threshold
                rec = df_records[idx]
                results.append({
                    "ticket_id": rec["ticket_id"],
                    "similarity_pct": round(similarity_pct * 100, 1),
                    "similarity_score": round(similarity_pct, 4),
                    "title": rec["title"],
                    "category": rec["category"],
                    "priority": rec["priority"],
                    "status": rec["status"],
                    "resolution_notes": rec.get("resolution_notes") or "No resolution logged yet.",
                    "is_above_threshold": similarity_pct >= self.threshold
                })

        # Sort by highest similarity
        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        return results[:top_n]
