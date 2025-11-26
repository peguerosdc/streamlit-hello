import os
import streamlit as st
from supabase import create_client, Client
import random
from collections import defaultdict

# Obtener datos del archivo .streamlit/secrets.toml
url: str = os.getenv("SUPABASE_URL") or st.secrets["SUPABASE_URL"]
key: str = os.getenv("SUPABASE_KEY") or st.secrets["SUPABASE_KEY"]

supabase: Client = create_client(url, key)

def load_test_data_from_supabase_by_code(code_input:str):
    #Se ejecuto el siguiente código en supabase para poder hacer la búsqueda por prefijo:
    #```create or replace function find_test_instance_by_prefix(prefix text)
    #    returns setof test_instances as $$
    #    select *
    #    from test_instances
    #    where id::text ilike prefix || '%'
    #    limit 1;
    #    $$ language sql stable;```

    response = supabase.rpc(
        "find_test_instance_by_prefix",
        {"prefix": code_input}
    ).execute()

    if response.data:
        return response.data[0]
    return None

def load_answers_from_supabase_by_code(code_input:str):
    """
    Carga las respuestas desde Supabase para un test_instance_id
    que empieza con `code_input`. Devuelve un dict anidado:
    {
        question_id: {
            input_id: respuesta_completa
        }
    }
    """
    try:
        response = supabase.rpc(
            "find_answers_by_test_instance_id_prefix",
            {"prefix": code_input}
        ).execute()
        if not response.data:
            return {}
        return _normalize_answers(response.data)
    except Exception as e:
        error_msg = str(e)
        # Si es un timeout, intentar una alternativa más eficiente
        if "timeout" in error_msg.lower() or "57014" in error_msg:
            # Intentar cargar directamente por test_instance_id completo si lo tenemos
            # Primero necesitamos obtener el test_id completo
            test_record = load_test_data_from_supabase_by_code(code_input)
            if test_record and "id" in test_record:
                try:
                    # Cargar respuestas directamente por test_instance_id
                    response = supabase.table("answers").select("*").eq("test_instance_id", test_record["id"]).execute()
                    if response.data:
                        return _normalize_answers(response.data)
                except Exception:
                    pass
            # Si falla, retornar dict vacío y dejar que se carguen las respuestas de manera lazy
            print(f"Warning: No se pudieron cargar todas las respuestas debido a timeout. Error: {error_msg}")
            return {}
        else:
            # Para otros errores, relanzar
            raise

def _normalize_answers(answers_list:list[dict]):
    """
    Convierte la lista de respuestas en un dict indexado por question_id e input_id.
    """
    answers_dict = defaultdict(dict)
    for ans in answers_list:
        qid = ans["question_id"]
        iid = ans["input_id"]
        answers_dict[qid][iid] = ans
    return dict(answers_dict)


# -----------------------------------
# LOAD QUESTIONS AND INPUT STRUCTURES FROM SUPABASE
# -----------------------------------
import json
from collections import defaultdict

def load_section_questions_ids_from_db(subtest:str):
    """ 
    Carga los ids que corresponden a las preguntas de una seccion desde supabase section == subtest
    Esto esta aparte para tener mas control de qué ´reguntas se ponen en cada subtest
    """
    response = supabase.table("questions").select("id").eq("subtest", subtest).execute()
    if not response.data:
        return {}
    ids_list = [d["id"] for d in response.data]
    return ids_list

def load_input_structures_from_db(ids_list:list[str]): 
    response = supabase.table("questions_with_inputs").select("*").in_("question_id", ids_list).execute()
    if not response.data:
        return {}
    return _normalize_input_structures(response.data)

def _normalize_input_structures(input_structures_list:list[dict]):
    """
    Convierte la lista de estructuras de preguntas en un dict indexado por question_id.
    """
    #TODO: que sea un sorted dict
    input_structures_dict = defaultdict(dict)
    for qs in input_structures_list:
        qid = qs["question_id"]
        iid = qs["input_id"]
        
        qs["options"] = json.loads(qs["options"])        
        qs["question_text"] = qs["text"]
        # text_json es JSONB en la BD pero puede ser nulo
        if qs["text_json"] is not None:
            if isinstance(qs["text_json"], str):
                text_json_value = json.loads(qs["text_json"])
            else:
                text_json_value = qs["text_json"]
            qs["question_structure_text"] = text_json_value.get(iid, None)       

        input_structures_dict[qid][iid] = qs
        #si no tomo text de qid directo esto se puede quitar 🎃
        input_structures_dict[qid]["text"] = qs["text"]      

    return dict(input_structures_dict)


def inicialize_seed():
    if "seed" not in st.session_state.test_info:
        st.session_state.test_info["seed"] = random.randint(0, 1000000)

def load_subtest_structures_in_order(subtest:str): 
    """
    Esta funcion se usa para cargar las preguntas en subtest las preguntas y las estructuras en un formato adecuado para mostrarlas
    st.session_state[subtest]["questions_ids"] #aqui esta definido el orden de las preguntas
    st.session_state[subtest]["input_structures"][qid][iid]
    """
    #1. Inicializar subtest en session_state
    if subtest not in st.session_state:
        st.session_state[subtest] = {}
    #2. Poner los questions_ids en session_state de acuerdo a si el subtest es nuevo o en progreso
    if "questions_ids" not in st.session_state[subtest]:
        status = st.session_state["subtests_status"].get(subtest)
        
        if status == "new":
            st.session_state[subtest]["questions_ids"] = load_section_questions_ids_from_db(subtest)
        elif status == "in_progress":
            # Para tests in_progress: usar incomplete_questions para particionar
            if "incomplete_questions" in st.session_state[subtest]:
                incomplete_questions = st.session_state[subtest]["incomplete_questions"]
                all_questions = load_section_questions_ids_from_db(subtest)
                
                # Particionar: contestadas + no contestadas
                answered_questions = [q for q in all_questions if q not in incomplete_questions]
                unanswered_questions = [q for q in all_questions if q in incomplete_questions]
                
                # Ordenar: contestadas primero, luego no contestadas
                st.session_state[subtest]["questions_ids"] = answered_questions + unanswered_questions
                
                # El section_index ya esta inicializado en initialize.set_subtests_status() desde la base de datos -mas práctico-
            else:
                # Fallback: cargar todas en orden original
                st.session_state[subtest]["questions_ids"] = load_section_questions_ids_from_db(subtest)
        elif status == "complete":
            st.markdown("El subtest ya está completo")
    #3. Poner las estructuras en session_state de acuerdo a los questions_ids ya ordenados
    if "input_structures" not in st.session_state[subtest]:
        st.session_state[subtest]["input_structures"] = load_input_structures_from_db(st.session_state[subtest]["questions_ids"])