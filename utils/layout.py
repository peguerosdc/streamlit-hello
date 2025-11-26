import streamlit as st
from utils.navigation import navigation_buttons, navigation_buttons_for_admins, admins_ids

def check_connection_error():
    """
    Verifica si hay un error de conexión y muestra un diálogo modal.
    El usuario debe presionar un botón para continuar.
    Retorna True si hay error y el diálogo está activo.
    """
    if st.session_state.get("connection_error", False):
        # Crear un contenedor prominente para el error
        st.error("⚠️ **Error de conexión a internet**")
        st.warning("""
        **No pudimos guardar tu respuesta en el servidor.**
        
        Tu respuesta se guardó localmente en esta sesión, pero necesitamos conexión para sincronizarla.
        
        **Por favor:**
        1. Verifica tu conexión a internet
        2. Presiona el botón de abajo para intentar continuar
        """)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔄 Revisar conexión y continuar", key="retry_connection", use_container_width=True):
                # Limpiar el flag de error
                st.session_state["connection_error"] = False
                # Recargar la página para mantener el estado
                st.rerun()
        
        # Detener la ejecución de la página hasta que presionen el botón
        st.stop()

def global_sidebar():
    test_info = st.session_state.get("test_info", {})
    test_id = st.session_state.get("test_id", "anonimo")
    user_id = test_info.get("id", "anonimo")
    is_admin = user_id in admins_ids
    # Sección de código de recuperación
    st.sidebar.header("Código de recuperación")
    if test_id != "anonimo":
        st.sidebar.write(f"Tu código de recuperación es: `{test_id[:6]}`")
    else:
        st.sidebar.write("")

    st.sidebar.markdown("---")

    # Botón de agendar - usar una clave única basada en la página actual
    import hashlib
    page_key = st.session_state.get("page_name", "unknown")
    unique_key = f"agendar_especialista_{hashlib.md5(page_key.encode()).hexdigest()[:8]}"
    
    if st.sidebar.button("📅 Agenda con un especialista", key=unique_key):
        st.sidebar.markdown("[Haz clic aquí para agendar](https://tu-link-a-calendly-o-sitio.com)")

    st.sidebar.markdown("---")

    if is_admin:
        navigation_buttons_for_admins()
        st.sidebar.markdown("---")
        navigation_buttons()
    else:
        navigation_buttons()



def subtest_progress_bar(questions_set, default_structure_id = None, mandatory_structures = None):
    answered_questions_in_subtest = []
    if default_structure_id is None and mandatory_structures is None:
        print("Error: default_structure_id and mandatory_structures are None")
        return None
    elif default_structure_id is not None and mandatory_structures is None:
        for qid in questions_set:
            if st.session_state["answers"].get(qid, {}).get(default_structure_id, {}).get("response_text", None) is not None:
                answered_questions_in_subtest.append(qid)
    elif default_structure_id is None and mandatory_structures is not None:
        for qid in questions_set:
            for iid in mandatory_structures:
                if st.session_state["answers"].get(qid, {}).get(iid, {}).get("response_text", None) is not None:
                    answered_questions_in_subtest.append(qid)
    else:
        print("Error: default_structure_id and mandatory_structures can not be None at the same time")
        return None
    progress_ratio = len(answered_questions_in_subtest) / len(questions_set)
    st.progress(progress_ratio)

