import streamlit as st
import uuid
from datetime import datetime, timedelta
from country_state_city import Country, State, City
import random
from datetime import datetime, timedelta
import uuid
import random
import streamlit as st
from utils.questions.load import load_test_data_from_supabase_by_code, load_answers_from_supabase_by_code, inicialize_seed
from utils.questions.save import save_test_data_to_supabase
from utils.initialize import initialize_subtests_status, go_to_appropriate_section
from utils.welcome.validation import load_user_id_and_past_tests_from_supabase_by_email, create_user_in_supabase, spanish_to_boolean
#--------------------------------------- Funciones para inputs complicados ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
hisp_countries_iso2_dict_hisp = {
  "México": "MX",
  "Argentina": "AR",
  "Chile": "CL",
  "Colombia": "CO",
  "España": "ES",
  "Estados Unidos": "US",
  "Alemania": "DE",
  "Andorra": "AD",  
  "Belice": "BZ",
  "Bolivia": "BO",
  "Brasil": "BR",
  "Canadá": "CA",  
  "Costa Rica": "CR",
  "Cuba": "CU",
  "Ecuador": "EC",
  "El Salvador": "SV",  
  "Filipinas": "PH",
  "Francia": "FR",
  "Guatemala": "GT",
  "Guinea Ecuatorial": "GQ",
  "Honduras": "HN",
  "Italia": "IT",  
  "Nicaragua": "NI",
  "Panamá": "PA",
  "Paraguay": "PY",
  "Perú": "PE",
  "República Dominicana": "DO",
  "Uruguay": "UY",
  "Venezuela": "VE",
}
remaining_countries_iso2 = {
  "Afganistán": "AF",
  "Albania": "AL",
  "Argelia": "DZ",
  "Armenia": "AM",
  "Australia": "AU",
  "Austria": "AT",
  "Azerbaiyán": "AZ",
  "Bahamas": "BS",
  "Bangladés": "BD",
  "Barbados": "BB",
  "Baréin": "BH",
  "Bélgica": "BE",
  "Benín": "BJ",
  "Bielorrusia": "BY",
  "Birmania": "MM",
  "Bosnia y Herzegovina": "BA",
  "Botsuana": "BW",
  "Brunéi": "BN",
  "Bulgaria": "BG",
  "Burkina Faso": "BF",
  "Burundi": "BI",
  "Bután": "BT",
  "Cabo Verde": "CV",
  "Camboya": "KH",
  "Camerún": "CM",
  "Catar": "QA",
  "Chad": "TD",
  "China": "CN",
  "Chipre": "CY",
  "Comoras": "KM",
  "Congo": "CG",
  "Corea del Norte": "KP",
  "Corea del Sur": "KR",
  "Costa de Marfil": "CI",
  "Croacia": "HR",
  "Dinamarca": "DK",
  "Dominica": "DM",
  "Egipto": "EG",
  "Emiratos Árabes Unidos": "AE",
  "Eritrea": "ER",
  "Eslovaquia": "SK",
  "Eslovenia": "SI",
  "Estados Federados de Micronesia": "FM",
  "Estonia": "EE",
  "Etiopía": "ET",
  "Fiyi": "FJ",
  "Finlandia": "FI",
  "Gabón": "GA",
  "Gambia": "GM",
  "Georgia": "GE",
  "Ghana": "GH",
  "Granada": "GD",
  "Grecia": "GR",
  "Guyana": "GY",
  "Haití": "HT",
  "Hungría": "HU",
  "India": "IN",
  "Indonesia": "ID",
  "Irak": "IQ",
  "Irán": "IR",
  "Irlanda": "IE",
  "Islandia": "IS",
  "Islas Cook": "CK",
  "Islas Marshall": "MH",
  "Islas Salomón": "SB",
  "Israel": "IL",
  "Jamaica": "JM",
  "Japón": "JP",
  "Jordania": "JO",
  "Kazajistán": "KZ",
  "Kenia": "KE",
  "Kirguistán": "KG",
  "Kiribati": "KI",
  "Kuwait": "KW",
  "Laos": "LA",
  "Lesoto": "LS",
  "Letonia": "LV",
  "Líbano": "LB",
  "Liberia": "LR",
  "Libia": "LY",
  "Liechtenstein": "LI",
  "Lituania": "LT",
  "Luxemburgo": "LU",
  "Madagascar": "MG",
  "Malasia": "MY",
  "Malaui": "MW",
  "Maldivas": "MV",
  "Malí": "ML",
  "Malta": "MT",
  "Marruecos": "MA",
  "Mauricio": "MU",
  "Mauritania": "MR",
  "Moldavia": "MD",
  "Mónaco": "MC",
  "Mongolia": "MN",
  "Montenegro": "ME",
  "Mozambique": "MZ",
  "Namibia": "NA",
  "Nauru": "NR",
  "Nepal": "NP",
  "Nigeria": "NG",
  "Noruega": "NO",
  "Nueva Zelanda": "NZ",
  "Omán": "OM",
  "Países Bajos": "NL",
  "Pakistán": "PK",
  "Palaos": "PW",
  "Papúa Nueva Guinea": "PG",
  "Polonia": "PL",
  "Portugal": "PT",
  "Reino Unido": "GB",
  "República Centroafricana": "CF",
  "República Checa": "CZ",
  "República del Congo": "CG",
  "República Democrática del Congo": "CD",
  "Ruanda": "RW",
  "Rumanía": "RO",
  "Rusia": "RU",
  "Samoa": "WS",
  "San Cristóbal y Nieves": "KN",
  "San Marino": "SM",
  "San Vicente y las Granadinas": "VC",
  "Santa Lucía": "LC",
  "Santo Tomé y Príncipe": "ST",
  "Senegal": "SN",
  "Serbia": "RS",
  "Seychelles": "SC",
  "Sierra Leona": "SL",
  "Singapur": "SG",
  "Siria": "SY",
  "Somalia": "SO",
  "Sri Lanka": "LK",
  "Suazilandia (Esuatini)": "SZ",
  "Sudáfrica": "ZA",
  "Sudán": "SD",
  "Sudán del Sur": "SS",
  "Suecia": "SE",
  "Suiza": "CH",
  "Surinam": "SR",
  "Tailandia": "TH",
  "Tanzania": "TZ",
  "Tayikistán": "TJ",
  "Timor Oriental": "TL",
  "Togo": "TG",
  "Tonga": "TO",
  "Trinidad y Tobago": "TT",
  "Túnez": "TN",
  "Turkmenistán": "TM",
  "Turquía": "TR",
  "Tuvalu": "TV",
  "Ucrania": "UA",
  "Uganda": "UG",
  "Uzbekistán": "UZ",
  "Vanuatu": "VU",
  "Vietnam": "VN",
  "Yemen": "YE",
  "Yibuti": "DJ",
  "Zambia": "ZM",
  "Zimbabue": "ZW"
}
all_countries_iso2 = {**hisp_countries_iso2_dict_hisp, **remaining_countries_iso2}

def input_country(all_countries_iso2):
    countries = list(all_countries_iso2.keys())
    country = st.selectbox("País de residencia", countries)
    country_iso2 = all_countries_iso2[country]
    return country, country_iso2

def input_state(country_iso2):
    states = State.get_states_of_country(country_iso2)
    states_dict = {state.name: state.iso_code for state in states}
    state = st.selectbox("Estado de residencia", states_dict.keys())
    state_iso2 = states_dict[state]
    return state, state_iso2

def input_city(country_iso2, state_iso2):
    cities = City.get_cities_of_state(country_iso2, state_iso2)
    cities_dict = {city.name: city for city in cities}
    city = st.selectbox("Ciudad de residencia", cities_dict.keys())
    city = cities_dict[city]
    return city.name, city.latitude, city.longitude
#--------------------------------------- Desplegar pagina de bienvenida ---------------------------------------
#------------------------------------------------------------------------------------------------------------------
def load_previous_session(code_input):
    try:
        record = load_test_data_from_supabase_by_code(code_input)
        if record:
            st.session_state["test_id"] = record["id"]
            st.session_state["test_info"] = record 
            # Intentar cargar respuestas, pero no fallar si hay timeout
            try:
                st.session_state["answers"] = load_answers_from_supabase_by_code(code_input)
            except Exception as e:
                error_msg = str(e)
                if "timeout" in error_msg.lower() or "57014" in error_msg:
                    st.warning("⚠️ La sesión se cargó, pero algunas respuestas no pudieron cargarse debido a un timeout. Las respuestas se cargarán conforme las necesites.")
                    st.session_state["answers"] = {}
                else:
                    raise
            initialize_subtests_status()
            st.success("Sesión cargada correctamente.")
            go_to_appropriate_section()
            st.rerun()
        else:
            st.warning("No se encontró ninguna sesión con ese código.")
    except Exception as e:
        error_msg = str(e)
        if "timeout" in error_msg.lower() or "57014" in error_msg:
            st.error("⏱️ La consulta está tomando demasiado tiempo. Por favor, intenta de nuevo o contacta al soporte si el problema persiste.")
        else:
            st.error(f"Error al cargar la sesión: {error_msg}")


def _reset_progress_state():
    """Limpia el progreso del test previo para iniciar uno nuevo desde cero."""
    paid_subtests = st.session_state.get("paid_subtests", [])
    # Reset answers y estructuras por subtest
    st.session_state["answers"] = {}
    for subtest in paid_subtests:
        if subtest in st.session_state:
            st.session_state.pop(subtest)
    # Reset estados de subtests y orden
    st.session_state["subtests_status"] = {subtest: "new" for subtest in paid_subtests}
    st.session_state.pop("subtests_order", None)
    # Comenzar siempre desde bienvenida hasta que navigation determine la siguiente sección
    st.session_state["section"] = "bienvenida"
    st.session_state["subtest"] = paid_subtests[0] if paid_subtests else None


def _create_test_instance(user_id, form_payload):
    """Crea un nuevo test con la información capturada."""
    test_id = str(uuid.uuid4())
    seed = random.randint(0, 10000)
    test_info = {
        "id": test_id,
        "user_id": user_id,
        "seed": seed,
        "start_timestamp": str(datetime.now()),
        **form_payload,
    }
    _reset_progress_state()
    st.session_state["user_id"] = user_id
    st.session_state["test_id"] = test_id
    st.session_state["test_info"] = test_info
    inicialize_seed()
    save_test_data_to_supabase(test_info)
    st.success(f"Tu código es: `{test_id[:6]}`. Guárdalo para continuar después.")
    initialize_subtests_status()
    go_to_appropriate_section()
    st.rerun()


def _render_existing_user_options():
    """Muestra las opciones para usuarios existentes (reanudar o iniciar nuevo test)."""
    context = st.session_state.get("existing_user_options")
    if not context:
        return
    past_tests = context.get("past_tests", [])
    form_payload = context.get("form_payload", {})
    user_id = context.get("user_id")
    email = form_payload.get("email", "")

    st.info(f"El correo **{email}** ya cuenta con un historial en la plataforma.")

    if past_tests:
        st.write("**Retomar/consultar un test existente:**")
        for test in past_tests:
            try:
                timestamp = test.get("start_timestamp")
                if isinstance(timestamp, str):
                    timestamp = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                formatted_date = timestamp.strftime("%d/%m/%Y %H:%M")
            except Exception:
                formatted_date = str(test.get("start_timestamp", ""))
            test_code = test.get("test_id", "")[:6]
            if st.button(f"Test del {formatted_date} (Código: {test_code})", key=f"resume_{test.get('test_id')}"):
                st.session_state.pop("existing_user_options", None)
                load_previous_session(test_code)
                st.stop()
    else:
        st.write("No encontramos tests previos con ese correo.")

    st.write("**O empezar un test nuevo:**")
    if st.button("Empezar un test nuevo", key="new_test_existing_user"):
        st.session_state.pop("existing_user_options", None)
        _create_test_instance(user_id, form_payload)
        st.stop()

    if st.button("Ingresar otro correo", key="reset_existing_user"):
        st.session_state.pop("existing_user_options", None)
        st.rerun()

    st.stop()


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
        if "existing_user_options" in st.session_state:
            _render_existing_user_options()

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
                ["Sin estudios formales", "Primaria", "Secundaria", "Bachillerato o equivalente", 
                "Licenciatura", "Maestría", "Doctorado", "Posgrado", "Otro"],
                index=3 #Bachillerato o equivalente
            )
        occupation = st.text_input("Ocupación")  #este que puedan añadirse varios y que sea de selección pero q puedan agregar opciones
        country, country_iso2 = input_country(all_countries_iso2)
        state, state_iso2 = input_state(country_iso2)
        city, latitude, longitude = input_city(country_iso2, state_iso2)
        zipcode = st.text_input("Código postal") #Le damos preferencia  poner cp y luego presentamos estado y ciudad para verificar
        neurodivergence = st.selectbox("¿Tienes alguna condición de salud mental previamente diagnosticada?", ["Sí", "No"]) #desplegar opciones de condiciones neurodivergentes
        diagnostic_history = None
        if spanish_to_boolean[neurodivergence]:
            diagnostic_history = st.text_input("¿Cuál? (si son varias, puedes ponerlas separadas por comas)")
        referral_source = st.text_input("Código de descuento (opcional)")
        paid_package = "Premium" #eventualmente dependerá de la información que jalemos de stripe
        #TODO: verificar si el user_id ya existe en la base de datos, si existe, no se cree uno nuevo.
        # que cree un user_id con la menor fricción posible
        # que verifique todos los datos antes de guardarlos 
        if st.button("Comenzar"):
            if not name or not email or not birthdate or not sex or not gender_identity or not education_level or not occupation or not country or not city or not zipcode or not neurodivergence or not paid_package:
                st.warning("Por favor, completa todos los campos antes de continuar.")
            else:
                neurodivergence_bool = spanish_to_boolean[neurodivergence]
                if neurodivergence_bool and not diagnostic_history:
                    st.warning("Por favor, completa todos los campos antes de continuar.")
                else:
                    diagnostic_value = diagnostic_history.strip() if diagnostic_history else None
                    form_payload = {
                        "name": name.strip(),
                        "email": email.strip(),
                        "birthdate": str(birthdate),
                        "sex": sex,
                        "gender_identity": gender_identity.strip() if isinstance(gender_identity, str) else gender_identity,
                        "education_level": education_level,
                        "occupation": occupation.strip(),
                        "country": country,
                        "city": city,
                        "zipcode": zipcode.strip(),
                        "neurodivergent_label": neurodivergence_bool,
                        "diagnostic_history": diagnostic_value if neurodivergence_bool else None,
                        "referral_code": referral_source.strip() if referral_source else None,
                        "paid_package": paid_package,
                    }

                    user_id, past_tests = load_user_id_and_past_tests_from_supabase_by_email(email)
                    if user_id:
                        st.session_state["existing_user_options"] = {
                            "user_id": user_id,
                            "past_tests": past_tests or [],
                            "form_payload": form_payload,
                        }
                        st.rerun()
                    else:
                        user_id = create_user_in_supabase(email, name, user_id=None, is_data_fake=False)
                        if not user_id:
                            st.error("Error al crear el usuario. Por favor, intenta de nuevo.")
                        else:
                            _create_test_instance(user_id, form_payload)

    # REANUDAR SESIÓN
    elif st.session_state["welcome_mode"] == "resume":
        st.markdown("### Reanudar test")
        code_input = st.text_input("Ingresa tu código de sesión (los primeros caracteres del ID):")

        if st.button("Cargar sesión previa"):
            load_previous_session(code_input)
            

