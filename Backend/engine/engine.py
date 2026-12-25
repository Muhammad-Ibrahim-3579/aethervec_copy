"""Core VectorEngine coordinator for AetherVec."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from Backend.engine.config import EngineConfig, build_index
from Backend.engine.filters.filtered_search import _filtered_search
from Backend.engine.filters.metadata_index import MetadataIndex
from Backend.engine.record import VectorRecord
from Backend.engine.validation import validate_doc_id, validate_k, validate_vector


class VectorEngine:
    """Plug-and-play vector database engine decoupled from application text."""

    def __init__(self, config: Optional[EngineConfig] = None) -> None:
        self._config = config or EngineConfig()
        self._index = build_index(self._config)
        self._metadata_index = MetadataIndex()
        self._records: Dict[str, VectorRecord] = {}

    def insert(
        self,
        doc_id: str,
        vector: Sequence[float],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        doc_id = validate_doc_id(doc_id)
        vec = validate_vector(vector, self._config.dim)
        meta = dict(metadata) if metadata is not None else {}

        record = VectorRecord.create(doc_id, vec, meta)
        self._index.add(doc_id, vec)
        self._metadata_index.add(doc_id, meta)
        self._records[doc_id] = record

    def search(
        self,
        vector: Sequence[float],
        k: int = 10,
        where: Optional[Dict[str, Any]] = None,
        filter_mode: str = "pre",
    ) -> List[Tuple[str, float]]:
        k = validate_k(k)
        query = validate_vector(vector, self._config.dim)

        allowed: Optional[Set[str]] = None
        if where:
            allowed = self._metadata_index.query(where)
        return _filtered_search(
            self._index,
            query,
            k,
            allowed=allowed,
            mode=filter_mode,
        )

    def get(self, doc_id: str) -> Optional[VectorRecord]:
        return self._records.get(doc_id)

    def __len__(self) -> int:
        return len(self._records)