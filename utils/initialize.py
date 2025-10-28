import streamlit as st
import re
from pathlib import Path
from utils.dependencies import get_supabase
from utils.navigation import initialize_sections

def _initialize_subtests_status():
    if "subtests_status" not in st.session_state:
        st.session_state["subtests_status"] = {}
    
    # Solo consultar BD si tenemos un test_id válido (UUID, no "anonimo")
    test_id = st.session_state.get("test_id")
    if not test_id or test_id == "anonimo":
        # Usuario nuevo, no hay nada que cargar de BD
        return
    try:
        supabase = get_supabase()
        response = supabase.table("subtest_completion").select("*").eq("test_instance_id", test_id).execute()
        
        for row in response.data:
            subtest_name = row["subtest"]            
            if subtest_name in st.session_state["paid_subtests"]:
                if subtest_name not in st.session_state:
                    st.session_state[subtest_name] = {}
                if "question_index" not in st.session_state[subtest_name]:
                    st.session_state[subtest_name]["question_index"] = row["questions_completed"]
                if "incomplete_questions" not in st.session_state[subtest_name]:
                    st.session_state[subtest_name]["incomplete_questions"] = row["incomplete_questions"] #esto es una lista de qids
                if row["is_subtest_complete"] == True:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "complete"
                elif row["questions_completed"] < row["questions_total"]:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "in_progress"
                elif row["questions_completed"] is None:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "new"
                elif row["questions_completed"] == 0:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "new"
                else:
                    if subtest_name not in st.session_state["subtests_status"]:
                        st.session_state["subtests_status"][subtest_name] = "new"
            else:
                print(f"Subtest {subtest_name} no está en paid_subtests")
                    
    except Exception as e:
        # Si hay error consultando BD (ej: UUID inválido), simplemente no cargar nada
        print(f"Error cargando status de subtests: {e}")
        return
    
def _set_subtests_order():
    in_progress_subtests = [subtest for subtest in st.session_state["paid_subtests"] if st.session_state["subtests_status"].get(subtest) == "in_progress"]
    new_subtests = [subtest for subtest in st.session_state["paid_subtests"] if st.session_state["subtests_status"].get(subtest) == "new"]
    st.session_state["subtests_order"] = in_progress_subtests + new_subtests

# Función pública para recargar status desde BD (ej: después de cargar sesión)
def initialize_subtests_status():
    """Recarga el status de los subtests desde la base de datos"""
    _initialize_subtests_status()
    _set_subtests_order()

def initialize_page(section_name):
    """Inicializa una página seteando su nombre y sección en session_state"""
    if "page_name" not in st.session_state:
        st.session_state["page_name"] = section_name
    if "section" not in st.session_state:
        st.session_state["section"] = section_name

def go_to_appropriate_section():
    """
    Determina la sección apropiada según el estado de los tests.
    Se llama DESPUÉS de pasar por bienvenida.
    """
    # Si hay subtests en progress, ir al primero
    in_progress_subtests = [subtest for subtest in st.session_state["paid_subtests"] 
                           if st.session_state["subtests_status"].get(subtest) == "in_progress"]
    if in_progress_subtests:
        st.session_state["section"] = in_progress_subtests[0]
        st.session_state["subtest"] = in_progress_subtests[0]
        return
    
    # Si no hay in_progress pero hay nuevos, ir al primero
    new_subtests = [subtest for subtest in st.session_state["paid_subtests"] 
                   if st.session_state["subtests_status"].get(subtest) == "new"]
    if new_subtests:
        st.session_state["section"] = new_subtests[0]
        st.session_state["subtest"] = new_subtests[0]
        return
    
    # Si todos están completos, ir a resultados globales
    all_complete = all(st.session_state["subtests_status"].get(subtest) == "complete" 
                      for subtest in st.session_state["paid_subtests"])
    if all_complete:
        st.session_state["section"] = "resultados_globales"
        return

def inicialize_app():    
    initialize_sections()
    _initialize_test_infoplaceholders()    
    # Inicializar paid_subtests ANTES de cargar subtests_status. TODO: esto se jala de la BD
    if "paid_subtests" not in st.session_state:
        st.session_state["paid_subtests"] = [
            "criterios_diagnosticos",
            "factores_agudizantes_y_atenuantes",
            "diagnostico_diferencial",
            "comorbilidad_tp",
        ]     
    # SIEMPRE empezar en bienvenida (ahí obtienen/ingresan su código)
    if "section" not in st.session_state:
        st.session_state["section"] = "bienvenida"

#------------------------------------------------------------- SUBTESTS-------------------------------------------------------
from utils.questions.load import load_subtest_structures_in_order

def _get_subtest_status():
    pass #aqui ya lo vamos a tomar de session_state

def _initialize_subtest():
    """
        - Ponemos el pointer de subtest en donde deberíamos de ir       
    """
    section_name = st.session_state["section"]
    subtest = re.sub(r"resultados_", " ", section_name)
    if "subtest" not in st.session_state:
        st.session_state["subtest"] = subtest
    
        

def begin_or_continue_subtest():
    _initialize_subtest()    
    #solo cargamos sino hay input structures
    subtest = st.session_state["subtest"]
    if "input_structures" not in st.session_state[subtest] or "questions_ids" not in st.session_state[subtest]:        
        # Verificar si el subtest ya está completo
        subtest = st.session_state["subtest"]
        if st.session_state["subtests_status"].get(subtest, "unpaid") in ["in_progress", "new"]:
            load_subtest_structures_in_order(st.session_state["subtest"])    
        elif st.session_state["subtests_status"].get(subtest, "unpaid") == "complete":
            st.markdown(f"El subtest '{subtest}' ya está completo.")
            # Si está completo, redirigir a la página de resultados
            results_section = f"resultados_de_{subtest}"
            if results_section in st.session_state["sections"]:
                st.session_state["section"] = results_section
                st.rerun()
            else:
                st.warning(f"El subtest '{subtest}' ya está completo. Ve a la página de resultados.")
                return
        else:
            st.markdown(f"El subtest '{subtest}' no ha sido adquirido.")
            st.warning(f"El subtest '{subtest}' no está en el estado correcto. Ve a la página de resultados.")
            return
    else:
        print(f"El subtest '{subtest}' ya tiene input structures y questions_ids.")

def _initialize_test_infoplaceholders(): 
    if "test_id" not in st.session_state:
        st.session_state["test_id"] = "anonimo"
    if "test_info" not in st.session_state:
        st.session_state["test_info"] = {}
    if "answers" not in st.session_state:
        st.session_state["answers"] = {}
