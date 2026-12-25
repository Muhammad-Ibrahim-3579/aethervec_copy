from __future__ import annotations

from typing import Any, Dict, Optional, Set

from Backend.engine.structures.bst import BST
from Backend.engine.structures.hash_map import HashMap

OPERATORS = ("eq", "gte", "lte")


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class MetadataIndex:
    def __init__(
        self,
        equality_fields: tuple[str, ...] = ("department",),
        range_fields: tuple[str, ...] = ("year",),
    ) -> None:
        self.equality: Dict[str, HashMap] = {}
        for name in equality_fields:
            self.equality[name] = HashMap()
        self.ranges: Dict[str, BST] = {}
        for name in range_fields:
            self.ranges[name] = BST()

    def check(self, metadata: Dict[str, Any]) -> None:
        if not isinstance(metadata, dict):
            raise TypeError("metadata must be a dict")
        for name in self.ranges:
            value = metadata.get(name)
            if value is not None and not is_number(value):
                raise ValueError(f"{name} must be a number, got {value!r}")
        for name in self.equality:
            value = metadata.get(name)
            if value is not None and (
                isinstance(value, bool) or not isinstance(value, (str, int))
            ):
                raise ValueError(
                    f"{name} must be a string or a whole number, got {value!r}"
                )

    def add(self, doc_id: str, metadata: Dict[str, Any]) -> None:
        self.check(metadata)
        for name, table in self.equality.items():
            value = metadata.get(name)
            if value is None:
                continue
            ids = table.get(value)
            if ids is None:
                table.put(value, [doc_id])
            else:
                ids.append(doc_id)
        for name, tree in self.ranges.items():
            value = metadata.get(name)
            if value is not None:
                tree.insert(value, doc_id)

    def ids_where(self, where: Optional[Dict[str, Any]]) -> Optional[Set[str]]:
        if where is None:
            return None
        if not isinstance(where, dict):
            raise TypeError("where must be a dict or None")
        if len(where) == 0:
            return None
        result: Optional[Set[str]] = None
        for name, condition in where.items():
            if name in self.equality:
                found = self._equal_ids(name, condition)
            elif name in self.ranges:
                found = self._range_ids(name, condition)
            else:
                names = sorted(list(self.equality) + list(self.ranges))
                raise ValueError(f"cannot filter on {name!r}, use one of {names}")
            if result is None:
                result = found
            else:
                result = result & found
        return result

    def query(self, where: Optional[Dict[str, Any]]) -> Optional[Set[str]]:
        # keeping an alias so engine.py can call metadata_index.query(where)
        return self.ids_where(where)

    def _equal_ids(self, name: str, value: Any) -> Set[str]:
        if isinstance(value, (dict, list, set, tuple)):
            raise ValueError(f"{name} filter needs a single value, got {value!r}")
        ids = self.equality[name].get(value)
        if ids is None:
            return set()
        return set(ids)

    def _range_ids(self, name: str, condition: Any) -> Set[str]:
        low: Optional[float] = None
        high: Optional[float] = None
        if is_number(condition):
            low = condition
            high = condition
        elif isinstance(condition, dict) and len(condition) > 0:
            for operator, value in condition.items():
                if operator not in OPERATORS:
                    raise ValueError(
                        f"unknown operator {operator!r} for {name}, use one of {list(OPERATORS)}"
                    )
                if not is_number(value):
                    raise ValueError(f"{name} {operator} needs a number, got {value!r}")
                if operator in ("eq", "gte"):
                    low = value if low is None else max(low, value)
                if operator in ("eq", "lte"):
                    high = value if high is None else min(high, value)
        else:
            raise ValueError(
                f'{name} filter must be a number or a dict like {{"gte": 2022}}, got {condition!r}'
            )
        return set(self.ranges[name].range_query(low, high))