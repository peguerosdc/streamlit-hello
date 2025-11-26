import streamlit as st
from utils.initialize import begin_or_continue_subtest
from utils.questions.display import vspace
from utils.questions.display import translate_db_question_and_input_structures_logic_to_streamlit_logic
from utils.navigation import navigation_between_batches
from utils.layout import subtest_progress_bar, check_connection_error


def factores_agudizantes_y_atenuantes():
    # Verificar errores de conexión ANTES de hacer cualquier cosa
    check_connection_error()
    
    #title
    #st.set_page_config(layout="wide")
    st.title("Ruido en el diagnóstico")
    begin_or_continue_subtest()
    vspace(40)
    st.write("--------------------------------")
    #inicializar  y cargar
    
    # Definir subtest ANTES de usarlo
    subtest = st.session_state["subtest"]
    is_test_instance_info_complete = False
    is_intelgence_test_complete = True
    subtest_progress_bar(st.session_state[subtest]["questions_ids"], "fa_agud_aten_1_v1")
    batch_size = 2
    translate_db_question_and_input_structures_logic_to_streamlit_logic(
        subtest,
        "batch",
        qid = None,
        default_structure_id = "fa_agud_aten_1_v1",
        batch_size = batch_size,
        horizontal = False,
        reinforce_with_curious_fact = True,
    )
    st.write("--------------------------------")
    navigation_between_batches(subtest)
