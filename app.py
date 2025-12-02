import streamlit as st
from utils.initialize import inicialize_app
from no_pages.bienvenida import bienvenida
from no_pages.criterios_diagnosticos import criterios_diagnosticos
from no_pages.factores_agudizantes_y_atenuantes import factores_agudizantes_y_atenuantes
from no_pages.diagnostico_diferencial import diagnostico_diferencial
from no_pages.resultados_de_factores_agudizantes_y_atenuantes import resultados_de_factores_agudizantes_y_atenuantes
from no_pages.resultados_de_criterios_diagnosticos import resultados_de_criterios_diagnosticos
from no_pages.resultados_globales import resultados_globales
from no_pages.comorbilidad_tp import comorbilidad_tp
#from no_pages.funciones_ejecutivas import funciones_ejecutivas    

st.set_page_config(page_title="ADHD Test")
 

#Inicializamos la app (setupear la primera seccion como bienvenida,
# _initialize_test_info:test_id, test_info, answers
#y la sidebar)
inicialize_app()
from utils.layout import global_sidebar
global_sidebar()
from utils.navigation import navigation_buttons_for_admins, admins_ids, navigation_buttons

#TODO mover esto a un router?
#Si la seccion es bienvenida, cargamos la pagina de bienvenida
if st.session_state["section"] == "bienvenida":
    bienvenida()

elif st.session_state["section"] == "breve_historial_y_habitos":
    #breve_historial()
    pass

elif st.session_state["section"] == "criterios_diagnosticos":
    criterios_diagnosticos()
elif st.session_state["section"] == "resultados_de_criterios_diagnosticos":
    resultados_de_criterios_diagnosticos()

elif st.session_state["section"] == "factores_agudizantes_y_atenuantes":
    st.session_state["subtest"] = "factores_agudizantes_y_atenuantes"
    factores_agudizantes_y_atenuantes()
elif st.session_state["section"] == "resultados_de_factores_agudizantes_y_atenuantes":
    st.session_state["subtest"] = "factores_agudizantes_y_atenuantes"
    print("Estamos en la secciónresultados_de_factores_agudizantes_y_atenuantes")
    resultados_de_factores_agudizantes_y_atenuantes()
elif st.session_state["section"] == "funciones_ejecutivas":
    #funciones_ejecutivas()
    pass
elif st.session_state["section"] == "diagnostico_diferencial":
    diagnostico_diferencial()
elif st.session_state["section"] == "resultados_globales":
    resultados_globales()
elif st.session_state["section"] == "comorbilidad_tp":
    st.session_state["subtest"] = "comorbilidad_tp"
    comorbilidad_tp()
elif st.session_state["section"] == "resultados_de_comorbilidad_tp":
    st.session_state["subtest"] = "comorbilidad_tp"
    # Importar y ejecutar el módulo de resultados (archivo con nombre numérico)
    import importlib.util
    import sys
    from pathlib import Path
    comorbilidad_results_path = Path(__file__).parent / "no_pages" / "12_resultados_de_comorbilidad_tp.py"
    spec = importlib.util.spec_from_file_location("resultados_de_comorbilidad_tp", comorbilidad_results_path)
    resultados_module = importlib.util.module_from_spec(spec)
    sys.modules["resultados_de_comorbilidad_tp"] = resultados_module
    spec.loader.exec_module(resultados_module)

# Páginas de resultados
elif "resultados_globales" in st.session_state["section"]:
    section_label = st.session_state["section"].replace("resultados_de_", "").replace("_", " ").title()
    st.markdown(f"## Resultados de {section_label}")
    st.success("✅ ¡Subtest completado!")
    
    ## Botón para continuar al siguiente subtest o resultados globales
    #if st.button("Continuar"):
    #    from utils.navigation import next_section
    #    next_section()
#
else:
    st.markdown(f"### Sección no encontrada: {st.session_state['section']}")

