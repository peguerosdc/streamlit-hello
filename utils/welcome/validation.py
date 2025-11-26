import re
from datetime import date, datetime
from supabase import create_client, Client
import os
import streamlit as st
import uuid

# Obtener datos del archivo .streamlit/secrets.toml
url: str = os.getenv("SUPABASE_URL") or st.secrets["SUPABASE_URL"]
key: str = os.getenv("SUPABASE_KEY") or st.secrets["SUPABASE_KEY"]

supabase: Client = create_client(url, key)


def _strip_or_none(value):
    if value is None:
        return None
    if isinstance(value, str):
        trimmed = value.strip()
        return trimmed if trimmed else ""
    return value


def validate_name(name):
    """Validate the participant name."""
    if name is None:
        return None
    cleaned = _strip_or_none(name)
    if not cleaned:
        st.warning("Por favor escribe tu nombre completo.")
        return None
    if len(cleaned) < 2:
        st.warning("Tu nombre debe tener al menos 2 caracteres.")
        return None
    return cleaned


EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")


def validate_email(email):
    """Validate email format."""
    if email is None:
        return None
    cleaned = _strip_or_none(email)
    if not cleaned:
        st.warning("Necesitamos un correo electrónico para enviarte tu código.")
        return None
    if not EMAIL_REGEX.match(cleaned):
        st.warning("Revisa tu correo electrónico, parece tener un formato inválido.")
        return None
    return cleaned.lower()


def validate_birthdate(birthdate):
    """Validate birthdate ensuring age between 18 and 120."""
    if birthdate is None:
        return None
    if not isinstance(birthdate, (date, datetime)):
        st.warning("Selecciona una fecha de nacimiento válida.")
        return None
    birth = birthdate.date() if isinstance(birthdate, datetime) else birthdate
    today = date.today()
    age = (today - birth).days / 365.25
    if age < 18:
        st.warning("Debes tener al menos 18 años para tomar este test.")
        return None
    if age > 120:
        st.warning("Por favor ingresa una fecha de nacimiento realista.")
        return None
    return birth.isoformat()


ALLOWED_SEX_OPTIONS = {"Femenino", "Masculino", "Prefiero no decir"}


def validate_sex(sex):
    """Validate sex selection."""
    if sex is None:
        return None
    if sex not in ALLOWED_SEX_OPTIONS:
        st.warning("Selecciona una opción válida en el campo de sexo.")
        return None
    return sex


ALLOWED_GENDER_OPTIONS = {"Femenino", "Masculino", "No binario", "Otro", "Prefiero no decir"}


def validate_gender_identity(gender_identity):
    """Validate gender identity."""
    if gender_identity is None:
        return None
    if gender_identity in ALLOWED_GENDER_OPTIONS:
        return gender_identity
    cleaned = _strip_or_none(gender_identity)
    if not cleaned:
        st.warning("Describe tu identidad de género o selecciona una opción.")
        return None
    return cleaned


ALLOWED_EDUCATION_LEVELS = {
    "Sin estudios formales",
    "Primaria",
    "Secundaria",
    "Preparatoria o equivalente",
    "Licenciatura",
    "Maestría",
    "Doctorado",
    "Posgrado",
    "Especialización",
    "Diplomado"    
}


def validate_education_level(level):
    if level is None:
        return None
    if level not in ALLOWED_EDUCATION_LEVELS:
        st.warning("Selecciona un nivel educativo válido.")
        return None
    return level


def validate_occupation(occupation):
    if occupation is None:
        return None
    cleaned = _strip_or_none(occupation)
    if not cleaned:
        st.warning("Cuéntanos a qué te dedicas.")
        return None
    return cleaned


ALLOWED_COUNTRIES = {
    "México",
    "Argentina",
    "Colombia",
    "Chile",
    "Perú",
    "España",
    "Estados Unidos",
    "Otro",
}


def validate_country(country):
    if country is None:
        return None
    if country not in ALLOWED_COUNTRIES:
        st.warning("Selecciona un país válido.")
        return None
    return country


def validate_city(city):
    if city is None:
        return None
    cleaned = _strip_or_none(city)
    if not cleaned:
        st.warning("Ingresa la ciudad donde resides.")
        return None
    return cleaned


ZIPCODE_REGEX = re.compile(r"^[A-Za-z0-9\-\s]{3,10}$")


def validate_zipcode(zipcode):
    if zipcode is None:
        return None
    cleaned = _strip_or_none(zipcode)
    if not cleaned:
        st.warning("Necesitamos tu código postal.")
        return None
    if not ZIPCODE_REGEX.match(cleaned):
        st.warning("Ingresa un código postal válido.")
        return None
    return cleaned.upper()


NEURO_OPTIONS = {"Sí", "No", True, False}


def validate_neurodivergence(neurodivergence):
    if neurodivergence is None:
        return None
    if neurodivergence not in NEURO_OPTIONS:
        st.warning("Selecciona si tienes una condición neurodivergente.")
        return None
    return neurodivergence


def validate_diagnostic_history(history):
    if history is None:
        return None
    cleaned = _strip_or_none(history)
    if not cleaned:
        st.warning("Cuéntanos tu diagnóstico previo o escribe 'sin información'.")
        return None
    return cleaned


def validate_referral_code(referral_code):
    if referral_code is None:
        return None
    cleaned = _strip_or_none(referral_code)
    if cleaned == "":
        return None
    if len(cleaned) < 3:
        st.warning("El código de descuento debe tener al menos 3 caracteres.")
        return None
    return cleaned


ALLOWED_PACKAGES = {"Premium", "Estándar", "Básico"}


def validate_paid_package(paid_package):
    if paid_package is None:
        return None
    if paid_package not in ALLOWED_PACKAGES:
        st.warning("Selecciona un paquete válido.")
        return None
    return paid_package



#--------------------------------------- Funciones para user_id y past tests ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
def load_user_id_and_past_tests_from_supabase_by_email(email):
    response = supabase.table("test_instances").select("id, user_id, start_timestamp").eq("email", email).execute()
    if response.data:
        user_id = response.data[0]["user_id"]
        past_tests = [{"test_id": test["id"], "start_timestamp": test["start_timestamp"]} for test in response.data]
        return user_id, past_tests
    return None, None
def create_user_in_supabase(email, name, user_id = None, is_data_fake = False):
    id = user_id if user_id else str(uuid.uuid4())
    user_data = {
        "id": id,
        "email": email,
        "name": name,
        "role": "user",
        "is_data_fake": is_data_fake,
        "created_at": datetime.now().isoformat(),  
        "updated_at": datetime.now().isoformat(),
    }
    response = supabase.table("users").insert(user_data).execute()
    if response.data:
        user_id = response.data[0]["id"]
        return user_id
    return None
#--------------------------------------- Funciones para manejo de cadenas de texto ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
spanish_to_boolean = {
    "Si": True,
    "Sí": True,
    "si": True,
    "no": False,
    "No": False,
}