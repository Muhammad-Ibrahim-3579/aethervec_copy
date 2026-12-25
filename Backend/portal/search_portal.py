"""Thesis Search Portal backend backed by SQLite chunks.db."""

from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional


class ChunkStore:
    def __init__(self, db_path: str | Path = "data/chunks.db") -> None:
        self._path = Path(db_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self._path)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                doc_id TEXT NOT NULL,
                title TEXT NOT NULL,
                department TEXT,
                year INTEGER,
                page INTEGER,
                text TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def upsert_chunk(
        self,
        chunk_id: str,
        doc_id: str,
        title: str,
        text: str,
        department: Optional[str] = None,
        year: Optional[int] = None,
        page: int = 1,
    ) -> None:
        self._conn.execute(
            """
            INSERT OR REPLACE INTO chunks
            (chunk_id, doc_id, title, department, year, page, text)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (chunk_id, doc_id, title, department, year, page, text),
        )
        self._conn.commit()

    def get_chunks(self, chunk_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        if not chunk_ids:
            return {}
        placeholders = ",".join("?" for _ in chunk_ids)
        rows = self._conn.execute(
            f"SELECT chunk_id, doc_id, title, department, year, page, text "
            f"FROM chunks WHERE chunk_id IN ({placeholders})",
            chunk_ids,
        ).fetchall()
        return {
            r[0]: {
                "chunk_id": r[0],
                "doc_id": r[1],
                "title": r[2],
                "department": r[3],
                "year": r[4],
                "page": r[5],
                "text": r[6],
            }
            for r in rows
        }


def search_theses(
    question: str,
    embedder: Any,
    engine: Any,
    chunk_store: ChunkStore,
    k: int = 10,
    where: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, Any]]:
    query_vec = embedder.embed(question)
    hits = engine.search(query_vec, k=k, where=where)
    chunk_ids = [cid for cid, _ in hits]
    meta_map = chunk_store.get_chunks(chunk_ids)

    grouped: Dict[str, Dict[str, Any]] = {}
    for cid, dist in hits:
        info = meta_map.get(cid)
        if not info:
            continue
        doc_id = info["doc_id"]
        if doc_id not in grouped:
            grouped[doc_id] = {
                "doc_id": doc_id,
                "title": info["title"],
                "department": info["department"],
                "year": info["year"],
                "best_distance": dist,
                "snippets": [],
            }
        entry = grouped[doc_id]
        entry["best_distance"] = min(entry["best_distance"], dist)
        if len(entry["snippets"]) < 3:
            entry["snippets"].append(info["text"][:280])

    return sorted(grouped.values(), key=lambda x: x["best_distance"])