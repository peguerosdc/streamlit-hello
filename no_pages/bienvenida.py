import streamlit as st
from utils.welcome.input_data import welcome_page

# Solo inicializar lo necesario para bienvenida (sin _require_session)
def bienvenida():
    # Asegurar que page_name esté definido
    if "page_name" not in st.session_state:
        st.session_state["page_name"] = "bienvenida"
    
    welcome_page()
    