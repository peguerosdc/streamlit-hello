"""Almacén de sesión independiente del framework UI."""

from __future__ import annotations

from typing import Any, MutableMapping, Optional, Protocol


class SessionStore(Protocol):
    def get(self, key: str, default: Any = None) -> Any: ...
    def __setitem__(self, key: str, value: Any) -> None: ...
    def __getitem__(self, key: str) -> Any: ...
    def __contains__(self, key: object) -> bool: ...
    def pop(self, key: str, default: Any = None) -> Any: ...
    def update(self, data: MutableMapping[str, Any]) -> None: ...
    def as_dict(self) -> dict: ...


class DictSessionStore:
    """Sesión en memoria (tests y futuros backends no-Streamlit)."""

    def __init__(self, data: Optional[dict] = None):
        self._data: dict = data if data is not None else {}

    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def __setitem__(self, key: str, value: Any) -> None:
        self._data[key] = value

    def __getitem__(self, key: str) -> Any:
        return self._data[key]

    def __contains__(self, key: object) -> bool:
        return key in self._data

    def pop(self, key: str, default: Any = None) -> Any:
        return self._data.pop(key, default)

    def update(self, data: MutableMapping[str, Any]) -> None:
        self._data.update(data)

    def as_dict(self) -> dict:
        return self._data


class MappingSessionStore:
    """Adapta un mapping externo (p.ej. st.session_state) al protocolo SessionStore."""

    def __init__(self, mapping: MutableMapping[str, Any]):
        self._mapping = mapping

    def get(self, key: str, default: Any = None) -> Any:
        return self._mapping.get(key, default)

    def __setitem__(self, key: str, value: Any) -> None:
        self._mapping[key] = value

    def __getitem__(self, key: str) -> Any:
        return self._mapping[key]

    def __contains__(self, key: object) -> bool:
        return key in self._mapping

    def pop(self, key: str, default: Any = None) -> Any:
        return self._mapping.pop(key, default)

    def update(self, data: MutableMapping[str, Any]) -> None:
        self._mapping.update(data)

    def as_dict(self) -> dict:
        return dict(self._mapping)
