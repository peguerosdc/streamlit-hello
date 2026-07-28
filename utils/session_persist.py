"""Persistencia ligera de sesión vía query params (sobrevive reconnects)."""

from __future__ import annotations

import streamlit as st

from engine.domain.welcome import recovery_code
from engine.constants import SECTIONS


def sync_session_to_url() -> None:
    """Escribe code/section en la URL cuando hay sesión activa."""
    test_id = st.session_state.get("test_id")
    if not test_id or test_id == "anonimo":
        return
    code = recovery_code(test_id)
    section = st.session_state.get("section") or "bienvenida"
    try:
        current_code = st.query_params.get("code")
        current_section = st.query_params.get("section")
        if current_code != code:
            st.query_params["code"] = code
        if section and current_section != section:
            st.query_params["section"] = section
    except Exception:
        # query_params puede fallar en contextos raros; no tumbar la app
        pass


def try_restore_session_from_url() -> bool:
    """
    Si perdimos session_state pero la URL trae ?code=..., reanuda desde Supabase.
    Retorna True si restauró.
    """
    if st.session_state.get("_url_restore_attempted"):
        return False
    st.session_state["_url_restore_attempted"] = True

    test_id = st.session_state.get("test_id")
    if test_id and test_id != "anonimo":
        return False

    try:
        code = st.query_params.get("code")
    except Exception:
        return False
    if not code or len(str(code).strip()) < 4:
        return False

    from utils.welcome.input_data import load_previous_session

    section_hint = None
    try:
        section_hint = st.query_params.get("section")
    except Exception:
        section_hint = None

    # load_previous_session hace go_to_appropriate_section + rerun
    # Guardamos hint para aplicar después del restore si es sección de resultados
    if section_hint and section_hint in SECTIONS:
        st.session_state["_restore_section_hint"] = section_hint

    load_previous_session(str(code).strip())
    return True


def apply_restore_section_hint() -> None:
    """Si restauramos y había section en URL (p.ej. resultados), honrarla."""
    hint = st.session_state.pop("_restore_section_hint", None)
    if not hint:
        return
    if hint in st.session_state.get("sections", SECTIONS):
        st.session_state["section"] = hint
        if hint.startswith("resultados_de_"):
            st.session_state["subtest"] = hint[len("resultados_de_") :]
