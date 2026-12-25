from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

SNAPSHOT_VERSION = 1


def save_snapshot(
    path: str | Path,
    index_type: str,
    records: List[Tuple[str, List[float], Dict[str, Any]]],
    graph_state: Dict[str, Any] | None = None,
) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "version": SNAPSHOT_VERSION,
        "index_type": index_type,
        "records": [
            {"doc_id": doc_id, "vector": vec, "metadata": meta}
            for doc_id, vec, meta in records
        ],
        "graph_state": graph_state,
    }
    target.write_text(json.dumps(payload), encoding="utf-8")


def load_snapshot(path: str | Path) -> Dict[str, Any]:
    target = Path(path)
    if not target.exists():
        return {"version": SNAPSHOT_VERSION, "index_type": "hnsw", "records": [], "graph_state": None}
    return json.loads(target.read_text(encoding="utf-8"))