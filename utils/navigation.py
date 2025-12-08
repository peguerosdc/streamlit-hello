import streamlit as st
from pathlib import Path
import random
#probablemete esta parte de sections deba despues borrarse
#ahorita inicialize_sections esta en 1_Bienvenida.py, 

sections = [
    "bienvenida",
    "criterios_diagnosticos", #1
    "resultados_de_criterios_diagnosticos", #2
    "factores_agudizantes_y_atenuantes", #3
    "resultados_de_factores_agudizantes_y_atenuantes", #4
    "funciones_ejecutivas", #5
    "resultados_de_funciones_ejecutivas", #6
    "diagnostico_diferencial", #7
    "resultados_de_diagnostico_diferencial", #8
    "comorbilidad_tp", #9
    "resultados_de_comorbilidad_tp", #10
    "resultados_globales", #11
    "acciones_sugeridas" #12
]
admins_ids = [
    "8b355f01-e992-4f0b-b38a-08faa4f8e9e1"
] #TODO: poner un booleano en la base de datos para saber si es admin o no

def initialize_sections(): #TODO: las sections deben de depender del paquete pagado 🎃
    """Inicializa las sections en session_state si no existen"""
    if "sections" not in st.session_state:
        st.session_state["sections"] = sections

def get_sections():
    """Retorna las sections actuales"""
    return st.session_state.get("sections", [])
    
#poner navegacion entre preguntas
def navigation_between_questions(questions_set, answer_dict, subtest, mandatory_structures):
    # Botones de navegación
    col21, col22 = st.columns(2)
    with col21:
        if st.session_state[subtest]["question_index"] > 0:
            if st.button("Atrás"):
                st.session_state[subtest]["question_index"] -= 1
                st.rerun()
    with col22:
        # Verificar si todas las estructuras obligatorias están completas
        mandatory_structures_filled = all(answer_dict.get(structure) is not None for structure in mandatory_structures)
        
        if st.session_state[subtest]["question_index"] == len(questions_set) - 1:
            if mandatory_structures_filled:
                if st.button("Finalizar sección"):
                    next_section_name = "resultados_de_" + subtest
                    st.session_state["section"] = next_section_name
                    st.rerun()
            else:
                st.button("Finalizar sección", disabled=True)
        else:
            if mandatory_structures_filled:
                if st.button("Siguiente"):
                    st.session_state[subtest]["question_index"] += 1
                    
                    # Preparar siguiente dato curioso (determinista)
                    test_id = st.session_state.get("test_id", "anonimo")
                    next_question_index = st.session_state[subtest]["question_index"]
                    
                    # Preparar fact de lista personalizada si existe para este subtest
                    from utils.questions.display import _prepare_next_custom_curious_fact
                    _prepare_next_custom_curious_fact(subtest, test_id, next_question_index)
                    
                    # Preparar fact de lista principal (solo si no hay lista personalizada)
                    custom_facts_key = f"curious_facts_{subtest}_{test_id}"
                    if "curious_facts" in st.session_state and st.session_state.get("curious_facts") and custom_facts_key not in st.session_state:
                        next_deterministic_rng = random.Random(f"{test_id}_{subtest}_{next_question_index}_next_curious_fact")
                        random_index = next_deterministic_rng.randint(0, len(st.session_state["curious_facts"]) - 1)
                        st.session_state["curious_fact"] = st.session_state["curious_facts"][random_index]
                    
                    # Decidir si mostrar alternate después de avanzar
                    from utils.alternate import should_show_alternate_after_question
                    if should_show_alternate_after_question(
                        test_id=st.session_state.get("test_id", "anonimo"),
                        subtest=subtest,
                        question_index=st.session_state[subtest]["question_index"]
                    ):
                        st.session_state["show_alternate_now"] = True
                    
                    st.rerun()
            else:
                st.button("Siguiente", disabled=True)
                
def continue_test():
    """Marca que se debe continuar con el test después de mostrar el info collector."""
    # Esta función ya no necesita hacer nada porque la lógica está en criterios_diagnosticos.py
    # Solo hace rerun para volver al flujo normal
    st.rerun()

#Navegacion entre batches
def navigation_between_batches(subtest):
    total_questions = len(st.session_state[subtest]["questions_ids"])
    #end_idx = st.session_state[subtest]["end_idx"]
    if "batches_info" not in st.session_state[subtest]:
        st.session_state[subtest]["batches_info"] = {}
    if "is_batch_finished" not in st.session_state[subtest]["batches_info"]:
        st.session_state[subtest]["batches_info"]["is_batch_finished"] = False
    can_advance = st.session_state[subtest]["batches_info"]["is_batch_finished"]
    if "batch_index" not in st.session_state[subtest]:
        st.session_state[subtest]["batch_index"] = 0 #TODO calcular en donde vamos 
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.session_state[subtest]["batch_index"] > 0:
            if st.button("Anterior"):
                st.session_state[subtest]["batch_index"] -= 1
                st.rerun()
    with col2:
        # Verificar si estamos en el último batch
        batch_size = 2  # Debe coincidir con el batch_size usado en display.py
        last_batch = (total_questions - 1) // batch_size
        is_last_batch = st.session_state[subtest]["batch_index"] >= last_batch
        
        ## DEBUG COMPLETO DEL ESTADO
        #st.write("=== ESTADO COMPLETO ===")
        #st.write(f"subtest: {subtest}")
        #st.write(f"batch_index: {st.session_state[subtest]['batch_index']}")
        #st.write(f"question_index: {st.session_state[subtest].get('question_index', 'NO EXISTE')}")
        #st.write(f"total_questions: {total_questions}")
        #st.write(f"batch_size: {batch_size}")
        #st.write(f"last_batch: {last_batch}")
        #st.write(f"is_last_batch: {is_last_batch}")
        #st.write(f"can_advance: {can_advance}")
        #st.write(f"start_idx: {st.session_state[subtest].get('start_idx', 'NO EXISTE')}")
        #st.write(f"end_idx: {st.session_state[subtest].get('end_idx', 'NO EXISTE')}")
        #st.write(f"questions_ids length: {len(st.session_state[subtest]['questions_ids'])}")
        #st.write(f"incomplete_questions: {st.session_state[subtest].get('incomplete_questions', 'NO EXISTE')}")
        #st.write("========================")
        
        if not is_last_batch:
            if st.button("Siguiente", disabled=not can_advance):
                st.session_state[subtest]["batch_index"] += 1
                
                # Calcular question_index para el siguiente batch
                batch_size = 2
                next_question_index = st.session_state[subtest]["batch_index"] * batch_size
                test_id = st.session_state.get("test_id", "anonimo")
                
                # Preparar fact de lista personalizada si existe para este subtest
                from utils.questions.display import _prepare_next_custom_curious_fact
                _prepare_next_custom_curious_fact(subtest, test_id, next_question_index)
                
                # Preparar fact de lista principal (solo si no hay lista personalizada)
                custom_facts_key = f"curious_facts_{subtest}_{test_id}"
                if "curious_facts" in st.session_state and st.session_state.get("curious_facts") and custom_facts_key not in st.session_state:
                    next_deterministic_rng = random.Random(f"{test_id}_{subtest}_{next_question_index}_next_curious_fact")
                    random_index = next_deterministic_rng.randint(0, len(st.session_state["curious_facts"]) - 1)
                    st.session_state["curious_fact"] = st.session_state["curious_facts"][random_index]
                
                # Decidir si mostrar alternate después de avanzar
                from utils.alternate import should_show_alternate_after_question
                if should_show_alternate_after_question(
                    test_id=st.session_state.get("test_id", "anonimo"),
                    subtest=subtest,
                    question_index=next_question_index
                ):
                    st.session_state["show_alternate_now"] = True
                
                st.rerun()
        else:
            if st.button("Finalizar", disabled=not can_advance):
                subtest = st.session_state["subtest"]
                st.session_state["subtests_status"][subtest] = "complete"
                
                # Redirigir a la página de resultados
                results_section = f"resultados_de_{subtest}"
                if results_section in st.session_state["sections"]:
                    st.session_state["section"] = results_section
                st.rerun()

def next_section():
    #si va a la siguiente seccion pero de lo que esta in_progress o o en new
    subtest_ordered_list = st.session_state["subtests_order"]
    print("st.session_state[subtests_order]", st.session_state["subtests_order"])
    print("st.session_state[section]", st.session_state["section"])
    print("siguiente section (aun pasara por ensure section)", subtest_ordered_list[current_index + 1])
    current_index = subtest_ordered_list.index(st.session_state["section"])
    if current_index < len(subtest_ordered_list) - 1:
        st.session_state["subtest"] = subtest_ordered_list[current_index + 1]
        ensure_section()
        st.rerun()

def previous_section():
    subtest_ordered_list = st.session_state["subtests_order"]
    current_index = subtest_ordered_list.index(st.session_state["subtest"])
    if current_index > 0:
        st.session_state["subtest"] = subtest_ordered_list[current_index - 1]
        ensure_section()
    st.rerun()

#asegurar que vayamos a la parte que necesitamos de la siguiente sección
def ensure_section():
    current_index = sections.index(st.session_state["section"])
    
    if st.session_state["subtests_status"][st.session_state["subtest"]] == "complete":
        #la seccion debe tener "resultados"
        if "resultados" not in st.session_state["section"]:
            if current_index < len(sections) - 1:
                st.session_state["section"] = sections[current_index + 1]
    elif st.session_state["subtests_status"][st.session_state["subtest"]] == "in_progress":
        #la seccion no puede tener "resultados"
        if "resultados" in st.session_state["section"]:
            if current_index > 0:
                st.session_state["section"] = sections[current_index - 1]
    elif st.session_state["subtests_status"][st.session_state["subtest"]] == "new":
        #la seccion no puede tener "resultados"
        if "resultados" in st.session_state["section"]:
            if current_index > 0:
                st.session_state["section"] = sections[current_index - 1]

#---------------------------------------------------- BUTTONS DE NAVEGACION ENTRE SECCIONES ----------------------------------------------------
subtest_seo = {
    "criterios_diagnosticos": "Criterios Diagnosticos",
    "factores_agudizantes_y_atenuantes": "Factores de ruido en el diagnóstico",
    "funciones_ejecutivas": "Funciones Ejecutivas",
    "diagnostico_diferencial": "Diagnóstico Diferencial",
    "comorbilidad_tp": "Comorbilidad Trastornos de Personalidad",
}
def navigation_buttons():
    paid_subtests = st.session_state["paid_subtests"]
    if "test_id" in st.session_state and st.session_state["test_id"] != "anonimo":
        print("st.session_state[subtests_status]", st.session_state["subtests_status"])
        for idx, subtest in enumerate(paid_subtests):
            button = st.sidebar.button(
                f"Ir a {subtest_seo[subtest]}", 
                key=f"nav_btn_{subtest}_{idx}"
            )
            if button:
                st.session_state["subtest"] = subtest
                st.session_state["section"] = subtest
                ensure_section()
                st.rerun()
        
        # Verificar si hay subtests en el status antes de usar all()
        if paid_subtests and all(subtest in st.session_state["subtests_status"] for subtest in paid_subtests):
            results_available = all(st.session_state["subtests_status"][subtest] == "complete" for subtest in paid_subtests)
        else:
            results_available = False
            
        if st.sidebar.button("Ir a resultados globales", disabled=not results_available, key="nav_btn_resultados"):
            st.session_state["section"] = "resultados_globales"
            st.rerun()
        if st.sidebar.button("Ir a acciones sugeridas", disabled=not results_available, key="nav_btn_acciones"):
            st.session_state["section"] = "acciones_sugeridas"
            st.rerun()


def navigation_buttons_for_admins():
    for i, section in enumerate(sections):
        button = st.sidebar.button(
            f"Ir a {section}",
            key=f"admin_nav_btn_{section}_{i}")
        if button:
            st.session_state["section"] = section
            st.rerun()
