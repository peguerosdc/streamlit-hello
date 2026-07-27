"""Lógica pura de respuestas."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any, Callable, Optional

from engine.constants import APP_SOURCE


def format_answer_row(
    *,
    test_instance_id: str,
    subtest: str,
    question_id: str,
    input_id: str,
    response_text: Any,
    response_value_function: Optional[Callable[[Any], Any]] = None,
    structure_version: int = 1,
    created_at: Optional[str] = None,
    app_source: str = APP_SOURCE,
) -> dict:
    """Estructura limpia para la tabla `answers` (sin session_state)."""
    data = {
        "test_instance_id": test_instance_id,
        "question_id": question_id,
        "input_id": input_id,
        "subtest": subtest,
        "response_text": response_text if response_text is not None else None,
        "response_value": (
            response_value_function(response_text)
            if response_value_function and response_text is not None
            else None
        ),
        "structure_version": structure_version,
        "app_input_key": f"{question_id}_{input_id}",
        "app_source": app_source,
        "created_at": created_at or datetime.now().isoformat(),
    }
    return data


def normalize_answers(answers_list: list[dict]) -> dict:
    """Lista de filas answers -> {question_id: {input_id: row}}."""
    answers_dict: dict = defaultdict(dict)
    for ans in answers_list:
        qid = ans["question_id"]
        iid = ans["input_id"]
        answers_dict[qid][iid] = ans
    return dict(answers_dict)


def apply_answer_to_local(
    answers: dict,
    question_id: str,
    input_id: str,
    formatted_answer: dict,
) -> dict:
    """Actualiza el dict local de answers (mutación controlada + retorno)."""
    if question_id not in answers:
        answers[question_id] = {}
    answers[question_id][input_id] = formatted_answer
    return answers
