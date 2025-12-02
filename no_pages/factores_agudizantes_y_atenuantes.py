import streamlit as st
from utils.initialize import begin_or_continue_subtest
from utils.questions.display import vspace
from utils.questions.display import translate_db_question_and_input_structures_logic_to_streamlit_logic
from utils.navigation import navigation_between_batches
from utils.layout import subtest_progress_bar, check_connection_error
from utils.alternate import show_alternate_content


def factores_agudizantes_y_atenuantes():
    # Verificar errores de conexión ANTES de hacer cualquier cosa
    check_connection_error()
    
    st.title("Ruido en el diagnóstico")
    begin_or_continue_subtest()
    vspace(40)
    st.write("--------------------------------")
    
    subtest = st.session_state["subtest"]
    
    # Inicializar flag de alternación
    if "alternate" not in st.session_state:
        st.session_state["alternate"] = True
    
    alternate = st.session_state.get("alternate", True)
    
    # Si acabamos de mostrar un collector, reactivar alternate para la siguiente iteración
    if not alternate:
        st.session_state["alternate"] = True
    
    # Calcular question_index para batches (batch_index * batch_size)
    batch_size = 2
    if "batch_index" not in st.session_state[subtest]:
        st.session_state[subtest]["batch_index"] = 0
    batch_index = st.session_state[subtest]["batch_index"]
    question_index = batch_index * batch_size
    
    # Mostrar alternate si está activado (solo cuando el usuario presiona "Siguiente")
    if alternate and st.session_state.get("show_alternate_now", False):
        alternate_shown = show_alternate_content(
            test_id=st.session_state["test_id"],
            subtest=subtest,
            question_index=question_index,
            alternate=True
        )
        # Si no se mostró ningún alternate, limpiar el flag
        if not alternate_shown:
            st.session_state["show_alternate_now"] = False
        return
    
    # Limpiar show_alternate_now si está activo pero no se mostró (evita que se muestre al interactuar con widgets)
    if alternate and st.session_state.get("show_alternate_now", False):
        st.session_state["show_alternate_now"] = False
    
    # Mostrar preguntas del test normal
    subtest_progress_bar(st.session_state[subtest]["questions_ids"], "fa_agud_aten_1_v1")
    translate_db_question_and_input_structures_logic_to_streamlit_logic(
        subtest,
        "batch",
        qid = None,
        default_structure_id = "fa_agud_aten_1_v1",
        batch_size = batch_size,
        horizontal = False,
        reinforce_with_curious_fact = True,
        probability_of_curious_fact = 0.40,
        different_curious_facts_list = None
    )
    st.write("--------------------------------")
    navigation_between_batches(subtest)
