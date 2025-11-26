import streamlit as st
from utils.initialize import begin_or_continue_subtest
from utils.questions.display import translate_db_question_and_input_structures_logic_to_streamlit_logic, vspace
from utils.navigation import navigation_between_questions
from utils.layout import check_connection_error
from utils.questions.display import set_subtest_format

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
    print("subtest", subtest)
    print("-------------------------------- ")
    print("st.session_state[subtest]", st.session_state[subtest])
    #print("st.session_state", st.session_state)
    print("--------------------------------")
    question_set_ids = st.session_state[subtest]["questions_ids"]
    qid = question_set_ids[st.session_state[subtest]["question_index"]] 
    is_test_instance_info_complete = False
    is_intelgence_test_complete = True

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