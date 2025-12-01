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
    
    # Inicializar alternate si no existe
    if "alternate" not in st.session_state:
        st.session_state["alternate"] = True
    
    alternate = st.session_state.get("alternate", True)
    
    # FLUJO CORRECTO:
    # 1. Si alternate es False, significa que acabamos de mostrar un collector,
    #    así que SIEMPRE mostrar pregunta del test normal y reactivar alternate
    # 2. Si alternate es True, mostrar pregunta del test normal
    # 3. La decisión de mostrar alternate se hace en navigation_between_questions
    #    cuando el usuario presiona "Siguiente"
    
    if not alternate:
        # Acabamos de mostrar un collector, ahora mostrar pregunta del test normal
        # y reactivar alternate para la siguiente iteración
        st.session_state["alternate"] = True
    
    # Verificar si debemos mostrar un alternate en esta ejecución
    # IMPORTANTE: show_alternate_now solo se establece en navigation_between_questions
    # cuando el usuario presiona "Siguiente", y se limpia cuando el usuario guarda exitosamente
    # 
    # CRÍTICO: Solo mostrar alternate si:
    # 1. alternate es True (no acabamos de mostrar un collector)
    # 2. show_alternate_now es True (se decidió mostrar después de presionar "Siguiente")
    # 
    # Si show_alternate_now está en True, significa que se decidió mostrar un alternate después
    # de presionar "Siguiente". En ese caso, lo mostramos y usamos st.stop() para detener la ejecución.
    if alternate and st.session_state.get("show_alternate_now", False):
        # Mostrar el alternate (esto usa st.stop() y detiene la ejecución)
        alternate_shown = show_alternate_content(
            test_id=st.session_state["test_id"],
            subtest=subtest,
            question_index=st.session_state[subtest]["question_index"],
            alternate=True
        )
        # Si show_alternate_content retorna False, significa que no se mostró ningún alternate
        # (por ejemplo, no hay collectors disponibles). En ese caso, limpiar el flag.
        if not alternate_shown:
            st.session_state["show_alternate_now"] = False
        # Si alternate_shown es True, show_alternate_content usó st.stop() y detuvo la ejecución
        # show_alternate_now se limpiará cuando el usuario guarde exitosamente en las funciones ask_for_*
        # o cuando el pseudo_raven termine o responda
        return  # No debería llegar aquí porque show_alternate_content usa st.stop()
    
    # IMPORTANTE: Si llegamos aquí, significa que NO estamos mostrando el alternate.
    # Esto puede pasar por dos razones:
    # 1. show_alternate_now es False (no se decidió mostrar alternate)
    # 2. alternate es False (acabamos de mostrar un collector y ahora mostramos el test normal)
    #
    # Si show_alternate_now está en True pero no mostramos el alternate (porque alternate es False),
    # NO limpiamos el flag aquí, porque queremos que se muestre en el siguiente rerun cuando
    # alternate vuelva a ser True.
    #
    # Sin embargo, si show_alternate_now está en True y alternate también es True pero no mostramos
    # el alternate, significa que hay un problema. En ese caso, limpiamos el flag para evitar
    # que se muestre cuando el usuario interactúa con widgets del test normal (como radios).
    # Esto previene que se muestre cuando el usuario solo interactúa con radios del test normal.
    #
    # CRÍTICO: Si alternate es True y show_alternate_now es True pero no mostramos el alternate,
    # significa que show_alternate_content retornó False (no hay collectors disponibles o hubo un error).
    # En ese caso, ya limpiamos el flag arriba. Si llegamos aquí, show_alternate_now debería estar
    # en False. Si no lo está, lo limpiamos para evitar problemas.
    if alternate and st.session_state.get("show_alternate_now", False):
        # Si alternate es True y show_alternate_now es True pero no mostramos el alternate,
        # significa que hay un problema. Limpiamos el flag para evitar que se muestre
        # cuando el usuario interactúa con widgets del test normal.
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