"""Carga de tests/preguntas vía motor (UI Streamlit solo orquesta)."""

from __future__ import annotations

import json
import random
from collections import defaultdict

import streamlit as st

from engine.domain.answers import normalize_answers
from engine.repositories.factory import get_test_repository


def load_test_data_from_supabase_by_code(code_input: str):
    return get_test_repository().find_test_instance_by_prefix(code_input)


def load_answers_from_supabase_by_code(code_input: str):
    """
    Carga respuestas por prefijo de test_instance_id.
    Devuelve dict anidado {question_id: {input_id: row}}.
    """
    rows = get_test_repository().find_answers_by_prefix(code_input)
    return normalize_answers(rows) if rows else {}


def load_section_questions_ids_from_db(subtest: str):
    return get_test_repository().list_question_ids_for_subtest(subtest)


def load_input_structures_from_db(ids_list: list):
    if not ids_list:
        return {}
    rows = get_test_repository().list_input_structures_for_questions(ids_list)
    if not rows:
        return {}
    return _normalize_input_structures(rows)


def _normalize_input_structures(input_structures_list: list[dict]):
    input_structures_dict = defaultdict(dict)
    for qs in input_structures_list:
        qid = qs["question_id"]
        iid = qs["input_id"]

        options = qs.get("options")
        if isinstance(options, str):
            qs["options"] = json.loads(options)
        qs["question_text"] = qs["text"]
        if qs.get("text_json") is not None:
            text_json_value = qs["text_json"]
            if isinstance(text_json_value, str):
                text_json_value = json.loads(text_json_value)
            qs["question_structure_text"] = text_json_value.get(iid, None)

        input_structures_dict[qid][iid] = qs
        input_structures_dict[qid]["text"] = qs["text"]

    return dict(input_structures_dict)


def inicialize_seed():
    if "seed" not in st.session_state.test_info:
        st.session_state.test_info["seed"] = random.randint(0, 1000000)


def load_subtest_structures_in_order(subtest: str):
    if subtest not in st.session_state:
        st.session_state[subtest] = {}
    if "questions_ids" not in st.session_state[subtest]:
        status = st.session_state["subtests_status"].get(subtest)

        if status == "new":
            st.session_state[subtest]["questions_ids"] = load_section_questions_ids_from_db(
                subtest
            )
        elif status == "in_progress":
            if "incomplete_questions" in st.session_state[subtest]:
                incomplete_questions = st.session_state[subtest]["incomplete_questions"]
                all_questions = load_section_questions_ids_from_db(subtest)
                answered_questions = [
                    q for q in all_questions if q not in incomplete_questions
                ]
                unanswered_questions = [
                    q for q in all_questions if q in incomplete_questions
                ]
                st.session_state[subtest]["questions_ids"] = (
                    answered_questions + unanswered_questions
                )
            else:
                st.session_state[subtest]["questions_ids"] = (
                    load_section_questions_ids_from_db(subtest)
                )
        elif status == "complete":
            st.markdown("El subtest ya está completo")
    if "input_structures" not in st.session_state[subtest]:
        st.session_state[subtest]["input_structures"] = load_input_structures_from_db(
            st.session_state[subtest]["questions_ids"]
        )
