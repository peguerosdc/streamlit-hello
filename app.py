import streamlit as st
from utils.initialize import inicialize_app
from no_pages.bienvenida import bienvenida
from no_pages.criterios_diagnosticos import criterios_diagnosticos
from no_pages.factores_agudizantes_y_atenuantes import factores_agudizantes_y_atenuantes
from no_pages.diagnostico_diferencial import diagnostico_diferencial
from no_pages.resultados_de_factores_agudizantes_y_atenuantes import resultados_de_factores_agudizantes_y_atenuantes
from no_pages.resultados_de_criterios_diagnosticos import resultados_de_criterios_diagnosticos
#from no_pages.funciones_ejecutivas import funciones_ejecutivas
#from no_pages.diagnostico_diferencial import diagnostico_diferencial
#from no_pages.comorbilidad_tp import comorbilidad_tp    

st.set_page_config(page_title="ADHD Test")
 

#Inicializamos la app (setupear la primera seccion como bienvenida,
# _initialize_test_info:test_id, test_info, answers
#y la sidebar)
inicialize_app()
from utils.layout import global_sidebar
global_sidebar()
from utils.navigation import navigation_buttons_for_admins
navigation_buttons_for_admins()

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
#elif st.session_state["section"] == "comorbilidad_tp":
#    comorbilidad_tp()

# Páginas de resultados
elif "resultados" in st.session_state["section"]:
    st.markdown(f"## Resultados de {st.session_state['subtest'].replace('_', ' ').title()}")
    st.success("✅ ¡Subtest completado!")
    st.info("Aquí se mostrarán los resultados del subtest (próximamente)")
    
    ## Botón para continuar al siguiente subtest o resultados globales
    #if st.button("Continuar"):
    #    from utils.navigation import next_section
    #    next_section()
#
else:
    st.markdown(f"### Sección no encontrada: {st.session_state['section']}")

