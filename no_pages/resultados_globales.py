import streamlit as st
from utils.initialize import initialize_page
from utils.dependencies import get_supabase
from utils.results.llm_analysis import set_prompt_analysis_general, show_global_llm_response
section_name = "resultados_globales"
def resultados_globales():
    id = st.session_state.test_id   
    subtest = "global_results"
    section_name = "resultados_globales"
    st.set_page_config(layout="wide")
    initialize_page(section_name)
    st.session_state["subtest"] = "resultados_globales"
    st.title("Resultados Globales")
    st.divider()
    st.markdown("## Resultados Globales")
    st.divider()
    prompt = set_prompt_analysis_general(id)
    print("--------------------------------")
    print("PROMPT RESULTADOS GLOBALES")
    print("--------------------------------")
    print(prompt)
    print("--------------------------------")
    
    show_global_llm_response(id, {}, prompt)