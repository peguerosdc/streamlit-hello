"""
EJEMPLO DE USO DEL MÓDULO alternate.py

Este archivo muestra cómo usar el módulo alternate.py para agregar nuevos info collectors
y cómo integrarlo en cualquier test.
"""

import streamlit as st
from utils.alternate import register_collector, show_alternate_content

# ============================================================================
# EJEMPLO 1: Agregar un nuevo info collector
# ============================================================================

def show_my_custom_collector(test_id=None):
    """Ejemplo de función que muestra un collector personalizado."""
    st.write("### Este es mi collector personalizado")
    respuesta = st.text_input("Ingresa algo:")
    
    if st.button("Guardar"):
        # Guardar la respuesta
        if "my_custom_data" not in st.session_state:
            st.session_state["my_custom_data"] = {}
        st.session_state["my_custom_data"]["respuesta"] = respuesta
        
        # Después de responder, siempre mostrar el test normal
        st.session_state["alternate"] = False
        st.rerun()
    
    # Detener la ejecución aquí
    st.stop()

def is_my_custom_collector_finished():
    """Verifica si el collector está terminado."""
    return st.session_state.get("my_custom_data", {}).get("respuesta") is not None

# Registrar el collector
register_collector(
    name="my_custom_collector",
    show_function=show_my_custom_collector,
    priority=2,  # Misma prioridad que pseudo_raven
    probability=0.3,  # 30% de probabilidad
    is_finished_function=is_my_custom_collector_finished,
    display_key_prefix="custom"
)

# ============================================================================
# EJEMPLO 2: Agregar un collector de prioridad 3
# ============================================================================

def show_priority_3_collector(test_id=None):
    """Ejemplo de collector de prioridad 3."""
    st.write("### Collector de prioridad 3")
    # ... lógica del collector ...
    st.stop()

register_collector(
    name="priority_3_collector",
    show_function=show_priority_3_collector,
    priority=3,
    probability=0.2,  # 20% de probabilidad
    display_key_prefix="priority3"
)

# ============================================================================
# EJEMPLO 3: Usar en un test
# ============================================================================

def ejemplo_test():
    """Ejemplo de cómo usar show_alternate_content en cualquier test."""
    # Inicializar alternate si no existe
    if "alternate" not in st.session_state:
        st.session_state["alternate"] = True
    
    alternate = st.session_state.get("alternate", True)
    
    # Intentar mostrar contenido alternado
    # Si se muestra algo, la función usa st.stop() y no llegamos aquí
    show_alternate_content(
        test_id=st.session_state["test_id"],
        subtest=st.session_state["subtest"],
        question_index=st.session_state[st.session_state["subtest"]]["question_index"],
        alternate=alternate
    )
    
    # Si llegamos aquí, no se mostró ningún collector, mostrar pregunta del test normal
    st.session_state["alternate"] = True
    
    # ... mostrar pregunta del test normal ...
    # ... navegación entre preguntas ...

# ============================================================================
# NOTAS IMPORTANTES:
# ============================================================================
# 
# 1. PRIORIDADES:
#    - Prioridad 1: Siempre se muestran primero si están disponibles (ej: ask_missing_info)
#    - Prioridad 2: Se muestran con probabilidad si no hay de prioridad 1
#    - Prioridad 3: Se muestran después de que terminan los de prioridad 2
#
# 2. PROBABILIDAD:
#    - probability=1.0: Siempre se muestra si está disponible (solo para prioridad 1)
#    - probability=0.3: 30% de probabilidad de mostrar algo de esa prioridad
#    - Si hay múltiples collectors en la misma prioridad, se selecciona aleatoriamente
#
# 3. FUNCIONES REQUERIDAS:
#    - show_function: Debe usar st.stop() al final para detener la ejecución
#    - is_finished_function: Debe retornar True si el collector está terminado
#
# 4. ESTADO:
#    - Después de mostrar un collector, establecer st.session_state["alternate"] = False
#    - Después de mostrar el test normal, establecer st.session_state["alternate"] = True
#
# 5. DISPLAY_KEY:
#    - Se usa para rastrear si un collector ya fue mostrado para una pregunta
#    - Formato: f"{question_key}_{display_key_prefix}"

