"""Cliente Supabase sin acoplar a Streamlit."""

from __future__ import annotations

from typing import Optional

from supabase import Client, create_client

from engine.config import Settings, load_settings


def create_supabase_client(settings: Optional[Settings] = None) -> Client:
    cfg = settings or load_settings()
    return create_client(cfg.supabase_url, cfg.supabase_key)


def secrets_extra_from_streamlit() -> dict:
    """Permite que la capa UI inyecte st.secrets sin contaminar el motor."""
    try:
        import streamlit as st

        return {
            "SUPABASE_URL": st.secrets.get("SUPABASE_URL"),
            "SUPABASE_KEY": st.secrets.get("SUPABASE_KEY"),
        }
    except Exception:
        return {}
