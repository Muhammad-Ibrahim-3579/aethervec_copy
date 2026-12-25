# Backend/evaluation/filter_experiment.py
from __future__ import annotations

import random
import time
from typing import List, Set

from Backend.engine.filters.filtered_search import _filtered_search
from Backend.engine.indexes.base_index import BaseIndex
from Backend.evaluation.recall import recall_at_k


def run_filter_experiment(
    index: BaseIndex,
    ground_truth: BaseIndex,
    doc_ids: List[str],
    queries: List[List[float]],
    k: int = 10,
    selectivities: tuple[float, ...] = (0.01, 0.10, 0.50),
    seed: int = 42,
) -> List[dict]:
    rng = random.Random(seed)
    rows: List[dict] = []
    for sel in selectivities:
        count = max(1, int(len(doc_ids) * sel))
        allowed: Set[str] = set(rng.sample(doc_ids, count))
        for mode in ("pre", "post"):
            start = time.perf_counter()
            for q in queries:
                _filtered_search(index, q, k=k, allowed=allowed, mode=mode)
            elapsed_ms = (time.perf_counter() - start) * 1000.0 / max(1, len(queries))
            rec = recall_at_k(index, ground_truth, queries, k=k, allowed=allowed)
            rows.append(
                {
                    "selectivity": sel,
                    "mode": mode,
                    "avg_query_ms": round(elapsed_ms, 3),
                    "recall_at_k": round(rec, 4),
                }
            )
    return rows