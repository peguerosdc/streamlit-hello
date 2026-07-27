"""Configuración sin dependencia de Streamlit."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    supabase_url: str
    supabase_key: str
    database_url: Optional[str] = None
    db_host: Optional[str] = None
    db_port: Optional[str] = None
    db_name: Optional[str] = None
    db_user: Optional[str] = None
    db_password: Optional[str] = None
    openai_api_key: Optional[str] = None


def load_settings(
    *,
    env_file: Optional[Path] = None,
    extra: Optional[dict] = None,
) -> Settings:
    """Carga settings desde entorno.

    `extra` permite inyectar valores de `st.secrets` sin importar Streamlit
    en el motor (la capa UI pasa el dict).
    """
    if env_file is not None:
        load_dotenv(env_file)
    else:
        load_dotenv()

    merged = {**(extra or {})}
    def _get(name: str) -> Optional[str]:
        return os.getenv(name) or merged.get(name)

    url = _get("SUPABASE_URL")
    key = _get("SUPABASE_KEY")
    if not url or not key:
        raise ValueError(
            "Faltan SUPABASE_URL y/o SUPABASE_KEY. "
            "Configúralos en .env, variables de entorno o secrets de la UI."
        )

    return Settings(
        supabase_url=url,
        supabase_key=key,
        database_url=_get("DATABASE_URL"),
        db_host=_get("DB_HOST"),
        db_port=_get("DB_PORT"),
        db_name=_get("DB_NAME"),
        db_user=_get("DB_USER"),
        db_password=_get("DB_PASSWORD"),
        openai_api_key=_get("OPENAI_API_KEY"),
    )
