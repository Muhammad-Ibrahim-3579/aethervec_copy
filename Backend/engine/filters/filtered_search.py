"""Pre-filter and post-filter search strategies for AetherVec."""

from __future__ import annotations

from typing import List, Optional, Sequence, Set, Tuple

from Backend.engine.indexes.base_index import BaseIndex


def pre_filter_search(
    index: BaseIndex,
    query: Sequence[float],
    k: int,
    allowed: Optional[Set[str]] = None,
) -> List[Tuple[str, float]]:
    if allowed is not None and len(allowed) == 0:
        return []
    return index.search(query, k, allowed=allowed)


def post_filter_search(
    index: BaseIndex,
    query: Sequence[float],
    k: int,
    allowed: Optional[Set[str]] = None,
    oversample_factor: int = 5,
    max_candidates: int = 500,
) -> List[Tuple[str, float]]:
    if allowed is None:
        return index.search(query, k, allowed=None)
    if len(allowed) == 0:
        return []

    fetch_k = min(max(k * oversample_factor, k), max_candidates)
    raw_results = index.search(query, fetch_k, allowed=None)
    filtered = [(doc_id, dist) for doc_id, dist in raw_results if doc_id in allowed]
    return filtered[:k]


def _filtered_search(
    index: BaseIndex,
    query: Sequence[float],
    k: int,
    allowed: Optional[Set[str]] = None,
    mode: str = "pre",
    oversample_factor: int = 5,
) -> List[Tuple[str, float]]:
    if mode == "pre":
        return pre_filter_search(index, query, k, allowed=allowed)
    if mode == "post":
        return post_filter_search(
            index,
            query,
            k,
            allowed=allowed,
            oversample_factor=oversample_factor,
        )
    raise ValueError(f"unsupported filter mode: {mode!r} (expected 'pre' or 'post')")