"""Navegación y estado de subtests (puro)."""

from __future__ import annotations

from typing import Iterable, Mapping, Optional, Sequence

from engine.constants import DEFAULT_PAID_SUBTESTS, SECTIONS


def order_subtests(
    paid_subtests: Sequence[str],
    subtests_status: Mapping[str, str],
) -> list[str]:
    in_progress = [s for s in paid_subtests if subtests_status.get(s) == "in_progress"]
    new = [s for s in paid_subtests if subtests_status.get(s) == "new"]
    return in_progress + new


def resolve_appropriate_section(
    paid_subtests: Sequence[str],
    subtests_status: Mapping[str, str],
) -> tuple[str, Optional[str]]:
    """Devuelve (section, subtest_activo_o_None)."""
    in_progress = [s for s in paid_subtests if subtests_status.get(s) == "in_progress"]
    if in_progress:
        return in_progress[0], in_progress[0]

    new = [s for s in paid_subtests if subtests_status.get(s) == "new"]
    if new:
        return new[0], new[0]

    if paid_subtests and all(subtests_status.get(s) == "complete" for s in paid_subtests):
        return "resultados_globales", None

    # Fallback: primer paid o bienvenida
    if paid_subtests:
        return paid_subtests[0], paid_subtests[0]
    return "bienvenida", None


def status_from_completion_row(row: Mapping[str, object]) -> str:
    """Deriva status new|in_progress|complete desde fila subtest_completion."""
    if row.get("is_subtest_complete") is True:
        return "complete"
    completed = row.get("questions_completed")
    total = row.get("questions_total")
    if completed is None or completed == 0:
        return "new"
    if total is not None and completed < total:
        return "in_progress"
    return "new"


def build_subtests_status_from_rows(
    rows: Iterable[Mapping[str, object]],
    paid_subtests: Sequence[str],
) -> dict[str, str]:
    status = {s: "new" for s in paid_subtests}
    paid = set(paid_subtests)
    for row in rows:
        name = row.get("subtest")
        if name in paid:
            status[str(name)] = status_from_completion_row(row)
    return status


def results_section_for(subtest: str) -> str:
    return f"resultados_de_{subtest}"


def is_valid_section(section: str, sections: Sequence[str] = SECTIONS) -> bool:
    return section in sections


def default_paid_subtests() -> list[str]:
    return list(DEFAULT_PAID_SUBTESTS)
