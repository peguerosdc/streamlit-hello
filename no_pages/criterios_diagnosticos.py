import streamlit as st
from utils.initialize import begin_or_continue_subtest
from utils.questions.display import translate_db_question_and_input_structures_logic_to_streamlit_logic, vspace
from utils.navigation import navigation_between_questions, continue_test
from utils.layout import check_connection_error
from utils.questions.display import set_subtest_format
from utils.welcome.input_data_validation import ask_for_next_missing_info, find_next_missing_info_key
import random
from other_info_collectors.pseudo_raven import show_pseudo_raven_question, is_pseudo_raven_finished
def criterios_diagnosticos():
    # Verificar errores de conexión ANTES de hacer cualquier cosa
    check_connection_error()
    
    #title
    st.title("Criterios Diagnosticos")

    vspace(40)
    st.write("--------------------------------")
    #inicializar  y cargar
    begin_or_continue_subtest()
    section = st.session_state["section"]
    #0.  Traer la info para desplegar pregunta actual
    subtest = st.session_state["subtest"]
    question_set_ids = st.session_state[subtest]["questions_ids"]
    qid = question_set_ids[st.session_state[subtest]["question_index"]] 
    alternate = st.session_state.get("alternate", True)
    print("alternate", alternate)
    # Primero verificar si hay información faltante
    missing_key = find_next_missing_info_key(st.session_state["test_id"])
    is_test_instance_info_incomplete = missing_key is not None
    
    # Inicializar display_test si no existe
    if "display_test" not in st.session_state:
        st.session_state["display_test"] = {}
    
    # Crear una clave única para esta pregunta usando test_id y question_index
    question_key = f"{st.session_state['test_id']}_{subtest}_{st.session_state[subtest]['question_index']}"
    
    # Inicializar alternate si no existe
    if "alternate" not in st.session_state:
        st.session_state["alternate"] = True
    
    # Decidir si mostrar info collector (solo si hay información faltante)
    show_info_collector = False
    if is_test_instance_info_incomplete:
        # Si ya se mostró el info collector para esta pregunta, no volver a mostrarlo
        if question_key not in st.session_state["display_test"] or not st.session_state["display_test"][question_key]:
            # Decisión aleatoria determinista (30% de probabilidad) basada en la pregunta
            test_id = st.session_state.get("test_id", "anonimo")
            question_index = st.session_state[subtest]["question_index"]
            deterministic_rng = random.Random(f"{test_id}_{subtest}_{question_index}_info_collector")
            show_info_collector = deterministic_rng.random() < 0.3
    
    # Decidir si mostrar pregunta de inteligencia
    # Solo si:
    # 1. Estamos en modo alternate (no acabamos de responder una pregunta de inteligencia)
    # 2. NO hay información faltante (si hay info faltante, se muestra info collector)
    # 3. El test de inteligencia NO está terminado
    # 4. No se ha mostrado ya para esta pregunta
    show_intelligence_question = False
    if alternate and not is_test_instance_info_incomplete and not is_pseudo_raven_finished():
        intelligence_key = f"{question_key}_intelligence"
        # Si ya se mostró la pregunta de inteligencia para esta pregunta, no volver a mostrarla
        if intelligence_key not in st.session_state["display_test"] or not st.session_state["display_test"].get(intelligence_key, False):
            # Decisión aleatoria determinista (30% de probabilidad) basada en la pregunta
            test_id = st.session_state.get("test_id", "anonimo")
            question_index = st.session_state[subtest]["question_index"]
            deterministic_rng = random.Random(f"{test_id}_{subtest}_{question_index}_intelligence")
            show_intelligence_question = deterministic_rng.random() < 0.3
    
    # Mostrar info collector si hay info incompleta Y se decidió mostrarlo aleatoriamente
    if alternate and show_info_collector:
        ask_for_next_missing_info(st.session_state["test_id"])
        # ask_for_next_missing_info usa st.stop() para detener la ejecución
        # El rerun se hará cuando el usuario complete la información
    # Mostrar pregunta de inteligencia si se cumplen las condiciones
    elif show_intelligence_question:
        show_pseudo_raven_question()
        # show_pseudo_raven_question usa st.stop() para detener la ejecución
    else:
        # Mostrar pregunta del test normal
        # Después de mostrar el test normal, volver a activar alternate para la siguiente pregunta
        st.session_state["alternate"] = True
        translate_db_question_and_input_structures_logic_to_streamlit_logic(
            subtest,
            set_subtest_format(subtest),
            qid,
            reinforce_with_curious_fact = True
            )
        #navegacion entre preguntas
        #no deja pasar a la siguiente si hay estructuras obligatorias sin respuesta
        text_answer_dict = st.session_state.answers.get(qid, {})
        mandatory_structures = [input_id for input_id, structure in st.session_state[subtest]["input_structures"][qid].items() if isinstance(structure, dict) and structure["is_mandatory"]]
        
        navigation_between_questions(question_set_ids, text_answer_dict, subtest, mandatory_structures)