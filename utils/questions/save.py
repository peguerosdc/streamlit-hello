"""Persistencia de test/answers vía motor (UI Streamlit solo orquesta)."""

from __future__ import annotations

import copy
import uuid

import streamlit as st

from engine.domain.answers import format_answer_row as _engine_format_answer_row
from engine.repositories.factory import get_test_repository


def build_structured_test_data_from_session():
    """Transforma session test_info al formato de test_instances."""
    return {
        "id": st.session_state.get("test_id"),
        "user_id": str(uuid.uuid4()),  # legacy; preferir user_id de session
        "seed": st.session_state.test_info.get("seed"),
        "start_timestamp": st.session_state.test_info.get("start_timestamp"),
        "name": st.session_state.test_info.get("name"),
        "email": st.session_state.test_info.get("email"),
        "birthdate": st.session_state.test_info.get("birthdate"),
        "sex": st.session_state.test_info.get("sex"),
        "gender_identity": st.session_state.test_info.get("gender_identity"),
        "education_level": st.session_state.test_info.get("education_level"),
        "occupation": st.session_state.test_info.get("occupation"),
        "country": st.session_state.test_info.get("country"),
        "zipcode": st.session_state.test_info.get("zipcode"),
        "referral_code": st.session_state.test_info.get("referral_source"),
        "paid_package": st.session_state.test_info.get("paid_package"),
    }


def save_test_data_to_supabase(structured_test_data):
    get_test_repository().insert_test_instance(structured_test_data)


def update_test_data_to_supabase(test_instance_id, updates):
    """Actualiza campos específicos de test_instance."""
    try:
        get_test_repository().update_test_instance(test_instance_id, updates)
    except Exception as e:
        import httpx

        if isinstance(e, (httpx.ConnectError, httpx.TimeoutException)):
            st.session_state["connection_error"] = True
            print(f"Error de conexión al actualizar test_info: {e}")
        else:
            raise


def format_answer_structure_for_table_answers(
    subtest,
    question_id,
    input_id,
    response_text,
    response_value_function=None,
):
    """Crea la estructura limpia para la tabla answers (delega al motor)."""
    return _engine_format_answer_row(
        test_instance_id=st.session_state["test_id"],
        subtest=subtest,
        question_id=question_id,
        input_id=input_id,
        response_text=response_text if response_text is not None else None,
        response_value_function=response_value_function,
    )


def _save_answer_to_supabase(formatted_answer):
    try:
        return get_test_repository().upsert_answer(formatted_answer)
    except Exception as e:
        import httpx

        if isinstance(e, (httpx.ConnectError, httpx.TimeoutException)):
            st.session_state["connection_error"] = True
            print(f"Error de conexión al guardar respuesta: {e}")
            return None
        st.error(f"Error al guardar respuesta: {str(e)}")
        raise


def _save_answer_in_session_state(question_id, input_id, formatted_answer):
    if question_id not in st.session_state.answers:
        st.session_state.answers[question_id] = {}
    if input_id not in st.session_state.answers[question_id]:
        st.session_state.answers[question_id][input_id] = {}
    st.session_state.answers[question_id][input_id] = formatted_answer


def save_answer(
    subtest,
    question_id,
    input_id,
    structure_response,
    answer_dict,
    response_value_function=None,
):
    """
    Encapsula la logica de guardado.
    - Formatea la respuesta
    - actualiza answer_dict
    - guarda en session_state y luego en Supabase (local-first)
    """
    formatted_answer = format_answer_structure_for_table_answers(
        subtest,
        question_id,
        input_id,
        structure_response,
        response_value_function=response_value_function,
    )
    answer_dict_copy = copy.deepcopy(answer_dict)
    if structure_response is not None:
        answer_dict_copy[input_id] = formatted_answer
        _save_answer_in_session_state(question_id, input_id, formatted_answer)
        _save_answer_to_supabase(formatted_answer)
    return answer_dict_copy
