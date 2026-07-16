"""Embedding utilities."""
from __future__ import annotations

import numpy as np

def compute_consistency(embeddings: list[np.ndarray]) -> float:
    """Compute how consistent a set of embeddings are (e.g. for registration)."""
    if len(embeddings) < 2:
        return 1.0
    
    similarities = []
    for i in range(len(embeddings)):
        for j in range(i + 1, len(embeddings)):
            a = embeddings[i] / (np.linalg.norm(embeddings[i]) + 1e-8)
            b = embeddings[j] / (np.linalg.norm(embeddings[j]) + 1e-8)
            similarities.append(float(np.dot(a, b)))
            
    return sum(similarities) / len(similarities)
