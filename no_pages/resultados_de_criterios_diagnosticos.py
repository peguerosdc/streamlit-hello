import streamlit as st
from utils.initialize import initialize_page
from utils.dependencies import get_supabase
from utils.results.setup import setup_results_data, dict_to_dataframe, calculate_percentil
from wordcloud import WordCloud
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import matplotlib.pyplot as plt
from utils.results.llm_analysis import show_llm_response, set_prompt_criterios_diagnosticos
section_name = "resultados_de_criterios_diagnosticos"
spheres = False
def plot_histogram_with_percentil(data, patient_score, percentil, title):
    # Crear una copia del DataFrame para trabajar con él
    df = data.copy()
    scores = df["avg_score"].values
    
    # Filtrar valores NaN e infinitos
    scores = scores[np.isfinite(scores)]
    
    # Verificar que hay datos válidos
    if len(scores) == 0:
        st.warning(f"No hay datos válidos para mostrar el histograma: {title}")
        return
    
    # Verificar que patient_score es válido
    if patient_score is None or not np.isfinite(patient_score):
        st.warning(f"El score del paciente no es válido para: {title}")
        return
    
    # Verificar que percentil es válido
    if percentil is None or not np.isfinite(percentil):
        st.warning(f"El percentil no es válido para: {title}")
        return
    
    # Calcular histograma manualmente
    n_bins = 60
    counts, bin_edges = np.histogram(scores, bins=n_bins)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    
    # Calcular percentil promedio para cada bin
    population_scores = scores
    bin_percentiles = []
    for i in range(len(bin_centers)):
        # Encontrar todos los valores que caen en este bin
        bin_mask = (scores >= bin_edges[i]) & (scores < bin_edges[i+1])
        if i == len(bin_centers) - 1:  # Último bin incluye el valor máximo
            bin_mask = (scores >= bin_edges[i]) & (scores <= bin_edges[i+1])
        
        bin_values = scores[bin_mask]
        if len(bin_values) > 0:
            # Calcular percentil promedio del bin
            bin_percentile = np.mean([calculate_percentil(population_scores, val) for val in bin_values])
        else:
            bin_percentile = 0
        bin_percentiles.append(bin_percentile)
    
    # Función para obtener el color basado en el percentil
    def get_color_from_percentil(p):
        """Devuelve un color RGB basado en el percentil: azul claro (0-75%) a rojo oscuro (75-100%)"""
        if p <= 75:
            # De azul claro (173, 216, 230) a azul medio (100, 149, 237)
            ratio = p / 75.0
            r = int(173 + (100 - 173) * ratio)
            g = int(216 + (149 - 216) * ratio)
            b = int(230 + (237 - 230) * ratio)
        else:
            # De azul medio/morado (186, 85, 211) a rojo oscuro (139, 0, 0)
            ratio = (p - 75) / 25.0
            r = int(186 + (139 - 186) * ratio)
            g = int(85 + (0 - 85) * ratio)
            b = int(211 + (0 - 211) * ratio)
        return f"rgb({r}, {g}, {b})"
    
    # Crear colores para cada barra
    colors = [get_color_from_percentil(p) for p in bin_percentiles]
    
    # Calcular los anchos de cada bin (necesario para que las barras se vean correctas)
    bin_widths = np.diff(bin_edges) * 0.9  # 90% del ancho del bin para espacios
    
    # Crear el histograma con plotly.graph_objects usando una sola traza con múltiples colores
    fig = go.Figure(data=[go.Bar(
        x=bin_centers,
        y=counts,
        width=bin_widths,  # Ancho de cada barra individual
        marker_color=colors,
        marker_line=dict(width=0.5, color='white'),  # Pequeño borde blanco para separar barras
        hovertemplate='<b>Rango:</b> %{customdata[0]:.2f} - %{customdata[1]:.2f}<br>' +
                     '<b>Frecuencia:</b> %{y}<br>' +
                     '<b>Percentil promedio:</b> %{customdata[2]:.1f}%<extra></extra>',
        customdata=[[bin_edges[i], bin_edges[i+1], bin_percentiles[i]] for i in range(len(bin_centers))]
    )])
    
    # Actualizar el layout
    fig.update_layout(
        title=title,
        xaxis_title="Puntaje promedio",
        yaxis_title="Frecuencia",
        bargap=0.05,  # Espacio entre barras (5%)
        showlegend=False
    )
    
    # Agregar línea vertical para el score del paciente
    fig.add_vline(
        x=patient_score,
        line_dash="dash",
        line_color="red",
        line_width=3,
        annotation_text=f"Paciente: {percentil:.1f}%",
        annotation_position="top",
        annotation_font_size=12,
        annotation_font_color="red"
    )
    
    st.plotly_chart(fig, use_container_width=True)

map_cd_subdimensions_names = {
    # --- INATENCIÓN (A) ---
    "inatencion_a": "A: Falta de atención al detalle",
    "inatencion_b": "B: Dificultad para mantener la atención",
    "inatencion_c": "C: Parece no escuchar",
    "inatencion_d": "D: No sigue instrucciones o no termina tareas",
    "inatencion_e": "E: Dificultad para organizar tareas y actividades",
    "inatencion_f": "F: Desorganización",
    "inatencion_g": "G: Pérdida de objetos",
    "inatencion_h": "H: Inatención por estímulos externos",
    "inatencion_i": "I: Olvida actividades cotidianas",

    # --- HIPERACTIVIDAD / IMPULSIVIDAD (B) ---
    "hiperactividad_impulsividad_a": "A: Movimiento excesivo en su lugar",
    "hiperactividad_impulsividad_b": "B: Se levanta cuando debería permanecer sentado",
    "hiperactividad_impulsividad_c": "C: Inquietud física inapropiada",
    "hiperactividad_impulsividad_d": "D: Dificultad para seguir actividades recreativas",
    "hiperactividad_impulsividad_e": "E: Actúa como si tuviera un motor",
    "hiperactividad_impulsividad_f": "F: Habla en exceso",
    "hiperactividad_impulsividad_g": "G: Responde antes de que se terminen las preguntas",
    "hiperactividad_impulsividad_h": "H: Dificultad para esperar turno",
    "hiperactividad_impulsividad_i": "I: Interrumpe o se inmiscuye"
}

def plot_grouped_bars_with_gradient(percentiles_df, map_names, title):
    """
    Crea un gráfico de barras horizontales agrupadas con gradientes de color.
    
    Args:
        percentiles_df: DataFrame con columnas 'actual' e 'infancia' y índice con nombres bonitos
        map_names: Diccionario que mapea nombres técnicos a nombres bonitos
        title: Título del gráfico
    """
    # Crear un diccionario de orden basado en el orden en map_names
    order_dict = {name: idx for idx, name in enumerate(map_names.values())}
    
    # Ordenar el DataFrame según el orden en map_names
    # Solo incluir las filas que existen en el DataFrame y ordenarlas
    df_sorted = percentiles_df.copy()
    df_sorted['_order'] = df_sorted.index.map(order_dict)
    # Asignar un orden muy alto a los que no están en el diccionario (por si acaso)
    df_sorted['_order'] = df_sorted['_order'].fillna(9999)
    df_sorted = df_sorted.sort_values('_order', ascending=False).drop('_order', axis=1)  # Invertir el orden
    
    # Función para obtener color basado en percentil para "actual" (gradientes de azul)
    def get_color_actual(p):
        if p <= 75:
            # De azul muy claro a azul medio hasta 75%
            ratio = p / 75.0
            r = int(200 + (100 - 200) * ratio)  # De 200 a 100 (azul claro a medio)
            g = int(220 + (149 - 220) * ratio)  # De 220 a 149
            b = int(255 + (237 - 255) * ratio)  # De 255 a 237
            return f"rgb({r}, {g}, {b})"
        else:
            # De azul medio a azul oscuro para valores > 75%
            ratio = (p - 75) / 25.0  # Normalizar entre 75-100
            r = int(100 + (0 - 100) * ratio)    # De 100 a 0 (azul oscuro)
            g = int(149 + (0 - 149) * ratio)    # De 149 a 0
            b = int(237 + (139 - 237) * ratio)  # De 237 a 139
            return f"rgb({r}, {g}, {b})"
    
    # Función para obtener color basado en percentil para "infancia" (gradientes de morado)
    def get_color_infancia(p):
        if p <= 75:
            # De morado muy claro a morado medio hasta 75%
            ratio = p / 75.0
            r = int(230 + (186 - 230) * ratio)  # De 230 a 186 (morado claro a medio)
            g = int(200 + (85 - 200) * ratio)   # De 200 a 85
            b = int(250 + (211 - 250) * ratio)  # De 250 a 211
            return f"rgb({r}, {g}, {b})"
        else:
            # De morado medio a morado oscuro para valores > 75%
            ratio = (p - 75) / 25.0  # Normalizar entre 75-100
            r = int(186 + (128 - 186) * ratio)  # De 186 a 128 (morado oscuro)
            g = int(85 + (0 - 85) * ratio)      # De 85 a 0
            b = int(211 + (128 - 211) * ratio)  # De 211 a 128
            return f"rgb({r}, {g}, {b})"
    
    # Crear colores para cada barra
    colors_actual = [get_color_actual(p) for p in df_sorted['actual']]
    colors_infancia = [get_color_infancia(p) for p in df_sorted['infancia']]
    
    # Crear el gráfico
    fig = go.Figure()
    
    # Agregar barra para "actual"
    fig.add_trace(go.Bar(
        y=df_sorted.index,
        x=df_sorted['actual'],
        orientation='h',
        name='Actual',
        marker_color=colors_actual,
        marker_line=dict(width=0.5, color='white')
    ))
    
    # Agregar barra para "infancia"
    fig.add_trace(go.Bar(
        y=df_sorted.index,
        x=df_sorted['infancia'],
        orientation='h',
        name='Infancia',
        marker_color=colors_infancia,
        marker_line=dict(width=0.5, color='white')
    ))
    
    # Agregar línea vertical en percentil 75
    fig.add_vline(
        x=75,
        line_dash="dash",
        line_color="gray",
        line_width=2,
        annotation_text="Percentil 75",
        annotation_position="top",
        annotation_font_size=10
    )
    
    # Configurar el layout
    fig.update_layout(
        title=title,
        xaxis_title="Percentil",
        yaxis_title="Subdimensión",
        barmode='group',
        height=max(400, len(df_sorted) * 40),
        yaxis={'categoryorder': 'array', 'categoryarray': df_sorted.index.tolist()}
    )
    
    return fig
custom_colorscale_with_points = [
    [0, "blue"],
    [0.75, "purple"],
    [1, "red"]
]

#---------------------------------------------------------- PÁGINA PRINCIPAL ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------------------
def resultados_de_criterios_diagnosticos():
    st.set_page_config(layout="wide")
    initialize_page(section_name)
    st.session_state["subtest"] = "criterios_diagnosticos"
    
    id = st.session_state.test_id   
    subtest = st.session_state.subtest
    supabase = get_supabase()
    
    st.title("Resultados de Criterios Diagnosticos")
    
    # UNA SOLA LINEA - obtiene todo
    data = setup_results_data(subtest, id, limit=10000)
    st.divider()
    ## ----- Pestañas ----- PONGO AQUI AMBAS FORMAS DE HACER EL ANALISIS, CON Y SIN ESFERAS
    # Inicializar la pestaña seleccionada en session_state si no existe
    tab_key = f"{section_name}_selected_tab"
    if tab_key not in st.session_state:
        st.session_state[tab_key] = 0

    
    print("--------------------------------")
    print("st.session_state.answers: ", st.session_state.answers)
    print("--------------------------------")
    print("st.session_state.answers.keys(): ", st.session_state.answers.keys())
    print("--------------------------------")
    print("st.session_state.answers.values(): ", st.session_state.answers.values())
    print("--------------------------------")
    print("st.session_state.answers.items(): ", st.session_state.answers.items())
    print("--------------------------------")
    
    if spheres:
        tab_names = [
            "🤸🏽‍♂️Hiperactividad e 📲 inatenión",
            "📊 Hiperactividad e inatención por esferas",
            "🧩 Criterios diagnosticos",
            "📊🧩 Criterios por esferas",
        ]
        selected_tab = st.radio(
            "",
            options=list(range(len(tab_names))),
            format_func=lambda x: tab_names[x],
            horizontal=True,
            key=f"{tab_key}_radio",
            index=st.session_state[tab_key],
            label_visibility="collapsed"
        )
        st.session_state[tab_key] = selected_tab
        
        if selected_tab == 0:
            st.write("Puntuaciones totales por variedad (dimension)")
            st.dataframe(data.patient_dimensions_scores)
        elif selected_tab == 1:
            st.write("Puntuaciones totales por dimension desagregados por esferas")
        elif selected_tab == 2:
            st.write("Puntuaciones desagregadas por subdimension agregados por esfera")
        elif selected_tab == 3:
            st.write("Puntuaciones desagregadas por subdimension desagregados por esfera")
    else:
        tab_names = [
            "🤸🏽‍♂️📲 Hiperactividad e  inatenión",
            "🧩 Criterios diagnosticos",
        ]
        selected_tab = st.radio(
            "",
            options=list(range(len(tab_names))),
            format_func=lambda x: tab_names[x],
            horizontal=True,
            key=f"{tab_key}_radio",
            index=st.session_state[tab_key],
            label_visibility="collapsed"
        )
        st.session_state[tab_key] = selected_tab
        
        if selected_tab == 0:
            print("data.filtered_dims_df: ", data.filtered_dims_df)
            print("data.filtered_dims_df['actual']: ", data.filtered_dims_df['actual'])
            print("data.filtered_dims_df['infancia']: ", data.filtered_dims_df['infancia'])
            c1, c2 = st.columns(2)
            df = data.filtered_dims_df['actual']
            df1 = data.filtered_dims_df['infancia']
            with c1:
                dims_data = df[df["dimension"] == "hiperactividad_impulsividad"]
                patient_score = data.patient_dimensions_scores["hiperactividad_impulsividad"]["actual"]
                percentil = calculate_percentil(dims_data["avg_score"].values, patient_score)
                plot_histogram_with_percentil(dims_data, patient_score, percentil, "🤸🏽‍♂️ Distribución de puntajes para hiperactividad actual")

                subdims_data = df1[df1["dimension"] == "hiperactividad_impulsividad"]
                patient_score = data.patient_dimensions_scores["hiperactividad_impulsividad"]["infancia"]
                percentil = calculate_percentil(subdims_data["avg_score"].values, patient_score)
                plot_histogram_with_percentil(subdims_data, patient_score, percentil, "🧸⚽️ Distribución de puntajes para hiperactividad en la infancia")
            with c2:
                dims_data = df[df["dimension"] == "inatencion"]
                patient_score = data.patient_dimensions_scores["inatencion"]["actual"]
                percentil = calculate_percentil(dims_data["avg_score"].values, patient_score)
                plot_histogram_with_percentil(dims_data, patient_score, percentil, "📲 Distribución de puntajes para inatención actual")    
            
                subdims_data = df1[df1["dimension"] == "inatencion"]
                patient_score = data.patient_dimensions_scores["inatencion"]["infancia"]
                percentil = calculate_percentil(subdims_data["avg_score"].values, patient_score)
                plot_histogram_with_percentil(subdims_data, patient_score, percentil, "🧸 ✏️Distribución de puntajes para inatención en la infancia")
        
        elif selected_tab == 1:
            actual_subdims_data = data.filtered_subdims_df['actual']
            infancia_subdims_data = data.filtered_subdims_df['infancia']
            subdims_population_data = pd.concat([actual_subdims_data, infancia_subdims_data])          
        
            patient_subdimensions_scores_data = pd.DataFrame(data.patient_subdimensions_scores)
            filtered_data_percentiles_dict = {}
            for case in ["actual", "infancia"]:
                case_dict = {}
                for col in patient_subdimensions_scores_data:
                    percentil = calculate_percentil(subdims_population_data[(subdims_population_data.caso == case) & (subdims_population_data.subdimension == col)]["avg_score"].values,patient_subdimensions_scores_data.loc[case, col])
                    case_dict[col] = int(percentil)
                filtered_data_percentiles_dict[case] = case_dict
            filtered_data_percentiles_df = pd.DataFrame(filtered_data_percentiles_dict)
            c1, c2 = st.columns(2)
            height = 600
            width = 800
            with c1:
                st.subheader("Hiperactividad e impulsividad")
                st.write("Percentiles:")
                #hacer un mapa de calor con este dataframe
                percentiles_hip_df = filtered_data_percentiles_df.loc[[i for i in filtered_data_percentiles_df.index if "hiperactividad_impulsividad" in i]]
                percentiles_hip_df.index = [map_cd_subdimensions_names[i] for i in percentiles_hip_df.index]
                fig = px.imshow(percentiles_hip_df, text_auto=True, color_continuous_scale=custom_colorscale_with_points)
                fig.update_coloraxes(showscale=False)
                st.plotly_chart(fig, use_container_width=True, height=height, width=width)
                st.write("--------------------------------")
                # Grafico de barras horizontales agrupadas por dimension de los percentiles
                # Filtrar map_names para solo incluir las de hiperactividad
                hip_map_names = {k: v for k, v in map_cd_subdimensions_names.items() if "hiperactividad_impulsividad" in k}
                fig = plot_grouped_bars_with_gradient(
                    percentiles_hip_df, 
                    hip_map_names, 
                    "Percentiles por subdimensión - Hiperactividad e impulsividad"
                )
                st.plotly_chart(fig, use_container_width=True)
                st.write("--------------------------------")
                st.write("Puntaje promedio:")
                puntajes_hip_df = pd.DataFrame(patient_subdimensions_scores_data[[col for col in patient_subdimensions_scores_data.columns if "hiperactividad_impulsividad" in col]]).T
                puntajes_hip_df.index = [map_cd_subdimensions_names[i] for i in puntajes_hip_df.index]
                st.write(puntajes_hip_df)
            with c2:
                st.subheader("Inatención")
                st.write("Percentiles:")
                percentiles_inat_df = filtered_data_percentiles_df.loc[[i for i in filtered_data_percentiles_df.index if "inatencion" in i]]
                percentiles_inat_df.index = [map_cd_subdimensions_names[i] for i in percentiles_inat_df.index]
                fig = px.imshow(percentiles_inat_df, text_auto=True, color_continuous_scale=custom_colorscale_with_points)
                fig.update_coloraxes(showscale=False)
                st.plotly_chart(fig, use_container_width=True, height=height, width=width)
                st.write("--------------------------------")
                # Grafico de barras horizontales agrupadas por dimension de los percentiles
                # Filtrar map_names para solo incluir las de inatención
                inat_map_names = {k: v for k, v in map_cd_subdimensions_names.items() if "inatencion" in k}
                fig = plot_grouped_bars_with_gradient(
                    percentiles_inat_df, 
                    inat_map_names, 
                    "Percentiles por subdimensión - Inatención"
                )
                st.plotly_chart(fig, use_container_width=True)
                st.write("--------------------------------")
                st.write("Puntaje promedio:")
                puntajes_inat_df = pd.DataFrame(patient_subdimensions_scores_data[[col for col in patient_subdimensions_scores_data.columns if "inatencion" in col]]).T
                puntajes_inat_df.index = [map_cd_subdimensions_names[i] for i in puntajes_inat_df.index]
                st.write(puntajes_inat_df)
                
        #opcion de desplegar graficas de violín 
           
        #Nube de palabras de sus comentarios (pedirla al LLM)   
        #wordcloud = WordCloud(width=800, height=400, background_color='white').generate(data.patient_comments)
        #st.image(wordcloud.to_array(), use_container_width=True)
        #analisis de LLM:
        subtest_prompt_for_llm = set_prompt_criterios_diagnosticos(
            id,
            subtest,
            data.dict_percentiles_dimensions,
            data.dict_percentiles_subdimensions,
            data.patient_demographics)

        show_llm_response(subtest, id, data, subtest_prompt_for_llm)