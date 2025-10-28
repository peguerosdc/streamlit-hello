import streamlit as st
import uuid
from datetime import datetime, timedelta

import random
from datetime import datetime, timedelta
import uuid
import random
import streamlit as st
from utils.questions.load import load_test_data_from_supabase_by_code, load_answers_from_supabase_by_code, inicialize_seed
from utils.questions.save import save_test_data_to_supabase
from utils.initialize import initialize_subtests_status, go_to_appropriate_section
spanish_to_boolean = {
    "Sí": True,
    "No": False
}


def welcome_page(): #TODO: esto es solo para separar la logica de una, desepues se hara granular y con verificaciones
    st.markdown("""
    ## ¡Nos encanta que estés aquí!
    Este test está diseñado para ayudarte a explorar si los síntomas que presentas pueden estar relacionados con el TDAH u otras condiciones relacionadas.
    """)

    # Inicializar modo de bienvenida
    if "welcome_mode" not in st.session_state:
        st.session_state["welcome_mode"] = None

    if "questions" not in st.session_state:
        st.session_state["questions"] = {}

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Empezar nuevo test"):
            st.session_state["welcome_mode"] = "new"
            st.rerun()
    with col2:
        if st.button("Reanudar test con código"):
            st.session_state["welcome_mode"] = "resume"
            st.rerun()

    # NUEVO TEST
    if st.session_state["welcome_mode"] == "new":
        st.markdown("### Nuevo test")
        name = st.text_input("Nombre")
        email = st.text_input("Correo electrónico")
        birthdate = st.date_input(
            "Fecha de nacimiento",
            min_value=datetime.now() - timedelta(days=365 * 120),
            max_value=datetime.now() - timedelta(days=365 * 18),
            format="DD/MM/YYYY"
        )
        sex = st.selectbox("Sexo", [ "Femenino", "Masculino", "Prefiero no decir"])     
        gender_identity = st.selectbox("Género", ["Femenino", "Masculino", "No binario", "Otro", "Prefiero no decir"])
        if gender_identity == "Otro":
            gender_identity = st.text_input("Género (opcional)")
        education_level = st.selectbox(
                "Nivel educativo",
                ["Sin estudios formales", "Primaria", "Secundaria", "Preparatoria o equivalente",
                "Licenciatura", "Posgrado", "Otro"]
            )
        occupation = st.text_input("Ocupación")  #este que puedan añadirse varios y que sea de selección pero q puedan agregar opciones
        country = st.selectbox("País de residencia", [
                "México", "Argentina", "Colombia", "Chile", "Perú", "España", "Estados Unidos", "Otro"
            ])
        city = st.text_input("Ciudad de residencia")
        zipcode = st.text_input("Código postal")
        neurodivergence = st.selectbox("¿Tienes alguna condición neurodivergente?", ["Sí", "No"])
        diagnostic_history = "sin información"
        if neurodivergence == "Sí":
            diagnostic_history = False             #TODO: revisar si si funciona:, lo que que si neurodivergence es sí, diagnostic_history sea contestado antes de pasar a la siguiente sección
            diagnostic_history = st.text_input("¿Cuál? (si son varias, puedes ponerlas separadas por comas)")
        referral_source = st.text_input("Código de descuento (opcional)")
        paid_package = "Premium" #eventualmente dependerá de la información que jalemos de stripe

        if st.button("Comenzar"):
            if not name or not email or not birthdate or not sex or not gender_identity or not education_level or not occupation or not country or not city or not zipcode or not neurodivergence or not paid_package or not diagnostic_history:
                st.warning("Por favor, completa todos los campos antes de continuar.")
            else:
                test_id = str(uuid.uuid4())
                seed = random.randint(0, 10000)

                st.session_state["test_id"] = test_id
                if neurodivergence == "No":
                    diagnostic_history = None
                neurodivergence = spanish_to_boolean[neurodivergence]
                st.session_state["test_info"] = {
                    "id": test_id,
                    "user_id": str(test_id),  #PARCHE: este user_id debe tomarse de el usuario de therapia pero se pone así para que no chille supabase
                    "seed": seed,
                    "start_timestamp": str(datetime.now()),
                    "name": name,
                    "email": email,
                    "birthdate": str(birthdate),
                    "sex": sex,
                    "gender_identity": gender_identity,
                    "education_level": education_level,
                    "occupation": occupation,
                    "country": country,
                    "city": city,
                    "zipcode": zipcode,
                    "neurodivergent_label": neurodivergence,
                    "diagnostic_history": diagnostic_history,
                    "referral_code": referral_source,
                    "paid_package": paid_package
                }
                inicialize_seed()
                structured_test_data = st.session_state["test_info"]
                save_test_data_to_supabase(structured_test_data)
                st.success(f"Tu código es: `{test_id[:6]}`. Guárdalo para continuar después.") 
                initialize_subtests_status()
                go_to_appropriate_section()
                st.rerun()

    # REANUDAR SESIÓN
    elif st.session_state["welcome_mode"] == "resume":
        st.markdown("### Reanudar test")
        code_input = st.text_input("Ingresa tu código de sesión (los primeros caracteres del ID):")

        if st.button("Cargar sesión previa"):
            record = load_test_data_from_supabase_by_code(code_input)
            if record:
                st.session_state["test_id"] = record["id"]
                st.session_state["test_info"] = record 
                st.session_state["answers"] = load_answers_from_supabase_by_code(code_input) 
                initialize_subtests_status()
                st.success("Sesión cargada correctamente.")
                go_to_appropriate_section()
                st.rerun()
            else:
                st.warning("No se encontró ninguna sesión con ese código.")

