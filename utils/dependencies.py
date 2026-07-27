"""Compatibilidad Streamlit: cliente Supabase vía motor."""

from __future__ import annotations

import streamlit as st
from supabase import Client

from engine.config import load_settings
from engine.db.client import create_supabase_client, secrets_extra_from_streamlit


@st.cache_resource
def get_supabase() -> Client:
    settings = load_settings(extra=secrets_extra_from_streamlit())
    return create_supabase_client(settings)
