# Backend/engine/storage/wal.py
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional


class WriteAheadLog:
    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._fp = open(self._path, "a+", encoding="utf-8")

    def append_insert(
        self,
        doc_id: str,
        vector: List[float],
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        record = {
            "op": "insert",
            "doc_id": doc_id,
            "vector": [float(x) for x in vector],
            "metadata": metadata or {},
        }
        # writing one json line and syncing immediately for crash safety
        self._fp.write(json.dumps(record) + "\n")
        self._fp.flush()
        os.fsync(self._fp.fileno())

    def replay(self) -> Iterator[Dict[str, Any]]:
        if not self._path.exists():
            return
        with open(self._path, "r", encoding="utf-8") as reader:
            for line in reader:
                line = line.strip()
                if not line:
                    continue
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    # ignoring a torn final line left by a mid-write crash
                    break

    def close(self) -> None:
        if not self._fp.closed:
            self._fp.close()