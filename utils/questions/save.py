import uuid
import streamlit as st
from datetime import datetime
import supabase
import copy
from supabase import create_client, Client
import os

# Obtener datos del archivo .streamlit/secrets.toml
url: str = os.getenv("SUPABASE_URL") or st.secrets["SUPABASE_URL"]
key: str = os.getenv("SUPABASE_KEY") or st.secrets["SUPABASE_KEY"]

supabase: Client = create_client(url, key)

#---------------------------------------------------- SAVING TEST INSTANCE DATA TO SUPABASE
def build_structured_test_data_from_session(): #TODO: BORRAR? croe que al final esta función no se usa, revisar si para validar la terminamos usando 
    """
    Transforma `st.session_state.test_info` al formato estructurado que se guardará en Supabaseen la tabla tests
    """
    return { 
        "id": st.session_state.get("test_id"),
        "user_id": str(uuid.uuid4()),#st.session_state.get("user_id"),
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
        "paid_package": st.session_state.test_info.get("paid_package")
    }

def save_test_data_to_supabase(structured_test_data):
    supabase.table("test_instances").insert([structured_test_data]).execute()

def update_test_data_to_supabase(test_instance_id, updates):
    """Actualiza campos específicos de test_instance en Supabase."""
    try:
        supabase.table("test_instances").update(updates).eq("id", test_instance_id).execute()
    except Exception as e:
        # Manejo de errores de conexión
        import httpx
        if isinstance(e, (httpx.ConnectError, httpx.TimeoutException)):
            st.session_state["connection_error"] = True
            print(f"Error de conexión al actualizar test_info: {e}")
        else:
            raise


#---------------------------------------------------- SAVING ANSWERS TO QUESTIONS
def format_answer_structure_for_table_answers(
    subtest,
    question_id, 
    input_id, 
    response_text, 
    response_value_function=None
):
    """Crea la estructura limpia para la tabla answers.
    """
    data = {
        "test_instance_id": st.session_state["test_id"],
        "question_id": question_id,
        "input_id": input_id,
        "subtest": subtest,
        "response_text": response_text or None,
        "response_value": (
            response_value_function(response_text) 
            if response_value_function and response_text is not None 
            else None
        ),
        "structure_version": 1,
        "app_input_key": f"{question_id}_{input_id}",
        "app_source": "streamlit_with_supabase"
    }

    # Solo ponemos created_at si es realmente un insert
    if "created_at" not in data:
        data["created_at"] = datetime.now().isoformat()
    return data

def _save_answer_to_supabase(formatted_answer):
    try:
        response = (
            supabase.table("answers")
            .upsert(
                formatted_answer,
                #on_conflict=["test_instance_id", "question_id", "input_id"] esta da error pero parece necesario
            )
            .execute()
        )
        return response
    except Exception as e:
        # Manejo de errores de conexión
        import httpx
        if isinstance(e, (httpx.ConnectError, httpx.TimeoutException)):
            # Guardar flag de error de conexión
            st.session_state["connection_error"] = True
            print(f"Error de conexión al guardar respuesta: {e}")
            return None
        else:
            # Para otros errores, relanzar
            st.error(f"Error al guardar respuesta: {str(e)}")
            raise
def _save_answer_in_session_state(question_id, input_id, formatted_answer):
    if question_id not in st.session_state.answers:
        st.session_state.answers[question_id] = {}
    if input_id not in st.session_state.answers[question_id]:
        st.session_state.answers[question_id][input_id] = {}
    st.session_state.answers[question_id][input_id] = formatted_answer
    

def save_answer(subtest, question_id, input_id, structure_response, answer_dict, response_value_function=None):
    """
    Encapsula la logica de guardado.
    - Formatea la respuesta para la tabla answers
    - actualiza el diccionario de respuestas answer_dict (el que tiene las estructuras de la pregunta)
    - guarda la respuesta en supabase y en session_state
    - devuelve el diccionario de respuestas actualizado (solo cambia la respuesta si esta es diferente a la anterior)
    """
    formatted_answer = format_answer_structure_for_table_answers(
        subtest,
        question_id,
        input_id,
        structure_response,
        response_value_function=response_value_function
    )
    answer_dict_copy = copy.deepcopy(answer_dict)
    if structure_response is not None:
        answer_dict_copy[input_id] = formatted_answer
        
        # Guardar PRIMERO en session_state (siempre funciona)
        _save_answer_in_session_state(question_id, input_id, formatted_answer)
        
        # Luego intentar guardar en Supabase (puede fallar por conexión)
        _save_answer_to_supabase(formatted_answer)
        
    return answer_dict_copy

