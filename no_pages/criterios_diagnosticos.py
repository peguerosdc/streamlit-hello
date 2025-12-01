import streamlit as st
from utils.initialize import begin_or_continue_subtest
from utils.questions.display import translate_db_question_and_input_structures_logic_to_streamlit_logic, vspace
from utils.navigation import navigation_between_questions, continue_test
from utils.layout import check_connection_error
from utils.questions.display import set_subtest_format
from utils.alternate import show_alternate_content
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
    
    # Inicializar flag de alternación
    if "alternate" not in st.session_state:
        st.session_state["alternate"] = True
    
    alternate = st.session_state.get("alternate", True)
    
    # Si acabamos de mostrar un collector, reactivar alternate para la siguiente iteración
    if not alternate:
        st.session_state["alternate"] = True
    
    # Mostrar alternate si está activado (solo cuando el usuario presiona "Siguiente")
    if alternate and st.session_state.get("show_alternate_now", False):
        alternate_shown = show_alternate_content(
            test_id=st.session_state["test_id"],
            subtest=subtest,
            question_index=st.session_state[subtest]["question_index"],
            alternate=True
        )
        # Si no se mostró ningún alternate, limpiar el flag
        if not alternate_shown:
            st.session_state["show_alternate_now"] = False
        return
    
    # Limpiar show_alternate_now si está activo pero no se mostró (evita que se muestre al interactuar con widgets)
    if alternate and st.session_state.get("show_alternate_now", False):
        st.session_state["show_alternate_now"] = False
    
    # Mostrar pregunta del test normal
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