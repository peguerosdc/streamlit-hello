import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, Any, List, Tuple
from utils.initialize import initialize_page
from utils.dependencies import get_supabase
from utils.results.fetch_data import fetch_scores, fetch_population_scores, demographics_columns, fetch_patient_answers
from utils.results.filters import show_boolean_filters_based_on_demographics_columns, show_advanced_filters, filter_by_demographics
from utils.results.graphics import plot_polar_chart
from utils.results.llm_analysis import analyze_results, set_prompt_comorbilidad_tp
import re
from wordcloud import WordCloud
from utils.results.llm_analysis import show_llm_response
section_name = "resultados_de_comorbilidad_tp"

#---------------------------------------------------------- DATACLASS Y FUNCIONES AUXILIARES ----------------------------------------------------------
#------------------------------------------------------------------------------------------------------------------------------------------
from utils.results.setup import setup_results_data, calculate_percentil

# Mapeo de nombres de dimensiones (del diccionario a los nombres reales)
DIM_NAME_MAPPING = {
    "negatividad_emocional": "afectividad_negativa",
    "negatividad emocional": "afectividad_negativa",
    "Negatividad emocional": "afectividad_negativa",
    "desinhibición": "deshinibicion",
    "Desinhibición": "deshinibicion",
    "compulsividad": "compulsividad",
    "Compulsividad": "compulsividad",
}

def normalize_dimension_name(dim_name: str) -> str:
    """Normaliza el nombre de dimensión para comparación."""
    dim_lower = dim_name.lower().replace(" ", "_")
    # Buscar en el mapeo
    for key, value in DIM_NAME_MAPPING.items():
        if key.lower().replace(" ", "_") == dim_lower:
            return value
    # Si no está en el mapeo, devolver el nombre original en minúsculas con guiones bajos
    return dim_lower

def resultados_de_comorbilidad_tp():
    subdimensions_names = {
        'afectividad_negativa': {
            'eje 1': 'ansiedad',
  'eje 2': 'inseguridad_de_separación',
  'eje 3': 'labilidad_emocional',
  'eje 4': 'hostilidad',
  'eje 5': 'depresión'},
 'antagonismo': {'eje 3': 'manipulacion',
  'eje 1': 'grandiosidad',
  'eje 2': 'exhibicionismo',
  'eje 4': 'engaño',
  'eje 5': 'insensibilidad'},
 'deshinibicion': {'eje 1': 'irresponsabilidad',
  'eje 2': 'impulsividad',
  'eje 3': 'distracción',
  'eje 4': 'imprudencia',
  'eje 5': 'evitación de rutinas o responsabilidades'},
 'distanciamiento': {'eje 4': 'restricción afectiva',
  'eje 1': 'retirada emocional',
  'eje 2': 'evitación de la intimidad',
  'eje 3': 'anhedonia',
  'eje 5': 'sospecha'},
 'psicoticismo': {'eje 1': 'pensamiento inusual',
  'eje 2': 'experiencias perceptuales inusuales',
  'eje 3': 'creencias excéntricas',
  'eje 4': 'desorganización del pensamiento o del habla',
  'eje 5': 'desrealización o extrañeza del mundo'}}
  
    trastornos_dim_names = {
    "esquizotipico": {
        "dimensiones": [
            ("distanciamiento", "> a 80"),
            ("psicoticismo", "> a 80")
        ]
    },
    "esquizoide": {
        "dimensiones": [
            ("distanciamiento", "> a 93"),
            ("negatividad_emocional", "< a 20"),
            ("antagonismo", "< a 20")
        ]
    },
    "paranoide": {
        "dimensiones": [
            ("antagonismo", "> a 80"),
            ("negatividad_emocional", "> a 80")
        ]
    },
    "limite_borderline": {
        "dimensiones": [
            ("negatividad_emocional", "> a 93"),
            ("desinhibición", "> a 80")
        ]
    },
    "histrionico": {
        "dimensiones": [
            ("desinhibición", "> a 80"),
            ("distanciamiento", "< a 20")
        ]
    },
    "narcisista_grandioso": {
        "dimensiones": [
            ("Antagonismo", "> a 80"),
            ("Distanciamiento", "> a 80")
        ]
    },
    "narcisista_vulnerable": {
        "dimensiones": [
            ("Antagonismo", "> a 80"),
            ("Negatividad emocional", "> a 80"),
            ("Distanciamiento", "> a 80")
        ]
    },
    "antisocial": {
        "dimensiones": [
            ("Antagonismo", "> a 93"),
            ("Desinhibición", "> a 93"),
            ("Negatividad emocional", "< a 10")
        ]
    },
    "dependiente": {
        "dimensiones": [
            ("Negatividad emocional", "> a 80"),
            ("Distanciamiento", "< a 20")
        ]
    },
    "obsesivo_compulsivo_personalidad": {
        "dimensiones": [
            ("Compulsividad", "> a 80"),
            ("Desinhibición", "< a 20")
        ]
    },
    "evitativo": {
        "dimensiones": [
            ("Distanciamiento", "> a 80"),
            ("Negatividad emocional", "> a 80")
        ]
    }
}

  
    # Initialize page using the proper function
    st.set_page_config(layout="wide")
    initialize_page(section_name)
    st.session_state["subtest"] = "comorbilidad_tp"
    
    # Access session state inside the function, not at module level
    id = st.session_state.test_id   
    subtest = st.session_state.subtest
    supabase = get_supabase()
    
    st.title(f"📊 Resultados del test: {subtest.replace('_', ' ').title()}")
    
    # UNA SOLA LINEA - obtiene TODO
    data = setup_results_data(subtest, id)
    
    # Obtener todas las dimensiones únicas del paciente
    patient_dimensions = list(data.patient_dimensions_scores.keys())
    
    def reorder_dimensions_by_similarity(dimensions_scores: dict) -> list:
        """
        Reordena las dimensiones para que valores similares queden adyacentes en el círculo.
        Ejemplo: A=5, B=1, C=4, D=3, E=2 -> [A(5), C(4), D(3), E(2), B(1)]
        """
        # Convertir a lista de tuplas (dimension, score) y ordenar por score descendente
        dims_sorted = sorted(dimensions_scores.items(), key=lambda x: x[1], reverse=True)
        
        if len(dims_sorted) <= 1:
            return [d[0] for d in dims_sorted]
        
        # Algoritmo: empezar con el más alto, luego ir agregando el más cercano al último agregado
        ordered = [dims_sorted[0][0]]  # Empezar con el más alto
        remaining = dims_sorted[1:]  # Resto de dimensiones
        
        while remaining:
            last_score = dimensions_scores[ordered[-1]]
            # Encontrar el más cercano al último agregado
            closest_idx = min(range(len(remaining)), 
                            key=lambda i: abs(remaining[i][1] - last_score))
            ordered.append(remaining[closest_idx][0])
            remaining.pop(closest_idx)
        
        return ordered
    
    # Reordenar dimensiones para la telaraña
    reordered_dimensions = reorder_dimensions_by_similarity(data.patient_dimensions_scores)
    
    # ---- Pestañas ----
    tab1, tab2, tab3 = st.tabs(["🕸️ Telaraña de Dimensiones", "📊 Distribuciones", "🕸️ Telarañas de Subdimensiones"])

    
    def get_top_3_dimensions_by_percentile_distance(percentiles: dict) -> list:
        """Obtiene las 3 dimensiones con percentiles más lejanos de 50."""
        distances = []
        for dim, perc in percentiles.items():
            if perc is not None:
                distance = abs(perc - 50)
                distances.append((dim, perc, distance))
        
        # Ordenar por distancia descendente y tomar las 3 primeras
        distances.sort(key=lambda x: x[2], reverse=True)
        return [d[0] for d in distances[:3]]
    
    def filter_matching_disorders(top_3_dims: list, trastornos_dict: dict) -> list:
        """Filtra trastornos cuyas dimensiones estén completamente en top_3_dims."""
        matching = []
        top_3_dims_normalized = [normalize_dimension_name(d) for d in top_3_dims]
        
        for trastorno_name, trastorno_data in trastornos_dict.items():
            required_dims = trastorno_data["dimensiones"]
            required_dims_normalized = [normalize_dimension_name(dim_name) for dim_name, _ in required_dims]
            
            # Verificar si todas las dimensiones requeridas están en top_3_dims
            if all(dim in top_3_dims_normalized for dim in required_dims_normalized):
                matching.append({
                    "name": trastorno_name,
                    "dimensiones": required_dims,
                    "num_dims": len(required_dims)
                })
        
        return matching
    
    # Obtener las 3 dimensiones más lejanas de 50
    top_3_dimensions = get_top_3_dimensions_by_percentile_distance(data.dict_percentiles_dimensions)
    
    # Filtrar trastornos que coincidan
    matching_disorders = filter_matching_disorders(top_3_dimensions, trastornos_dim_names)
    
    # --- Contenido de la pestaña 1: Telaraña de Dimensiones y Diagnósticos ---
    with tab1:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("### Perfil de Dimensiones de Personalidad")
            st.markdown("Las dimensiones están ordenadas para que valores similares queden adyacentes en el círculo.")
            
            # Crear DataFrame para la telaraña de dimensiones
            # Preparar valores del usuario con nombres formateados
            user_dim_vals = {}
            for dim in reordered_dimensions:
                dim_name = dim.replace("_", " ").title()
                user_dim_vals[dim_name] = data.patient_dimensions_scores[dim]
            
            # Crear DataFrame pivotado desde filtered_dims_df
            if not data.filtered_dims_df.empty:
                # Filtrar solo las dimensiones que nos interesan
                dims_df_filtered = data.filtered_dims_df[
                    data.filtered_dims_df["dimension"].isin(reordered_dimensions)
                ].copy()
                
                # Renombrar dimensiones para que coincidan con user_dim_vals
                dims_df_filtered["dimension"] = dims_df_filtered["dimension"].apply(
                    lambda x: x.replace("_", " ").title()
                )
                
                # Pivotear: id como índice, dimension como columnas, avg_score como valores
                df_dims_polar = dims_df_filtered.pivot(
                    index="id", 
                    columns="dimension", 
                    values="avg_score"
                ).reset_index()
                
                # Asegurar que todas las dimensiones estén en el DataFrame (en el orden correcto)
                dim_names_ordered = [d.replace("_", " ").title() for d in reordered_dimensions]
                for dim_name in dim_names_ordered:
                    if dim_name not in df_dims_polar.columns:
                        df_dims_polar[dim_name] = 0.0
                
                # Reordenar columnas según el orden reordenado
                df_dims_polar = df_dims_polar[["id"] + dim_names_ordered]
            else:
                # Si no hay datos de población, crear DataFrame vacío con las columnas correctas
                dim_names_ordered = [d.replace("_", " ").title() for d in reordered_dimensions]
                df_dims_polar = pd.DataFrame(columns=["id"] + dim_names_ordered)
            
            # Graficar telaraña de dimensiones
            plot_polar_chart(df_dims_polar, "dimensions", user_dim_vals, "blue", "Reds")
        
        with col2:
            st.markdown("### Análisis de Trastornos de Personalidad")
            st.markdown(f"**Dimensiones analizadas (más lejanas de 50%):**")
            for dim in top_3_dimensions:
                perc = data.dict_percentiles_dimensions.get(dim, "N/A")
                st.write(f"- {dim.replace('_', ' ').title()}: {perc:.1f}%" if isinstance(perc, (int, float)) else f"- {dim.replace('_', ' ').title()}: {perc}")
            
            if matching_disorders:
                st.markdown("**Trastornos que coinciden con el perfil:**")
                for disorder in matching_disorders:
                    st.write(f"- {disorder['name'].replace('_', ' ').title()} ({disorder['num_dims']} dimensiones)")
                
                # Crear una gráfica unificada con todas las nubes en el mismo espacio
                if len(top_3_dimensions) >= 3:
                    # Espacio 3D: mostrar todos los trastornos juntos (2D se muestran como cilindros)
                    fig = create_unified_3d_plot(matching_disorders, top_3_dimensions, data)
                    st.plotly_chart(fig, use_container_width=True)
                elif len(top_3_dimensions) >= 2:
                    # Espacio 2D: mostrar todos los trastornos juntos
                    fig = create_unified_2d_plot(matching_disorders, top_3_dimensions, data)
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No se encontraron trastornos que coincidan completamente con las dimensiones analizadas.")

    # --- Contenido de la pestaña 2: Distribuciones ---
    with tab2:
        # Crear layout dinámico para 5 dimensiones (2 filas: 3 arriba, 2 abajo)
        cols_row1 = st.columns(3)
        cols_row2 = st.columns(2)
        all_cols = cols_row1 + cols_row2
        
        for idx, dim in enumerate(patient_dimensions[:5]):  # Limitar a 5 dimensiones
            with all_cols[idx]:
                dims_data = data.filtered_dims_df[data.filtered_dims_df["dimension"] == dim]
                population_data = [float(score) for score in dims_data["avg_score"].values]
                percentil = calculate_percentil(population_data, data.patient_dimensions_scores[dim])
                
                if percentil is not None:
                    title = f"{dim.replace('_', ' ').title()}\nPercentil: {percentil:.1f}%"
                else:
                    title = f"{dim.replace('_', ' ').title()}\n(Sin datos de población)"
                    
                fig = px.histogram(
                    dims_data,
                    x="avg_score",
                    title=title,
                    labels={"avg_score": "Puntaje", "count": "Frecuencia"}
                )

                # Línea vertical para usuario con percentil
                fig.add_vline(
                    x=data.patient_dimensions_scores[dim],
                    line_dash="dash",
                    line_color="red",
                    annotation_text=f"Tú: {percentil:.1f}%" if percentil is not None else "Sin datos",
                    annotation_position="top"
                )
                st.plotly_chart(fig, use_container_width=True)

    # --- Contenido de la pestaña 3: Telarañas de Subdimensiones ---
    with tab3:
        # Crear layout dinámico para 5 gráficas polares (2 filas: 3 arriba, 2 abajo)
        cols_row1 = st.columns(3)
        cols_row2 = st.columns(2)
        all_cols = cols_row1 + cols_row2
        
        def get_eje_number(subdim_name: str) -> int:
            """Extrae el número del eje de una subdimensión."""
            eje_match = re.search(r'eje[_\s]?(\d+)', subdim_name.lower())
            return int(eje_match.group(1)) if eje_match else 999  # 999 para ordenar al final si no hay match
        
        def get_display_name(dim: str, subdim_name: str) -> str:
            """Obtiene el nombre legible de una subdimensión desde el diccionario."""
            eje_match = re.search(r'eje[_\s]?(\d+)', subdim_name.lower())
            if eje_match:
                eje_num = eje_match.group(1)
                eje_key = f'eje {eje_num}'
                if dim in subdimensions_names and eje_key in subdimensions_names[dim]:
                    return subdimensions_names[dim][eje_key]
            # Fallback: nombre original formateado
            return subdim_name.replace("_", " ").title()
        
        for idx, dim in enumerate(patient_dimensions[:5]):  # Limitar a 5 dimensiones
            with all_cols[idx]:
                # Filtrar subdimensiones de esta dimensión
                dim_detail = data.filtered_subdims_df[
                    data.filtered_subdims_df["subdimension"].str.startswith(dim + "_")
                ]
                
                if not dim_detail.empty:
                    # Crear DataFrame pivotado
                    df_dim = dim_detail.pivot(index="id", columns="subdimension", values="avg_score")
                    
                    # Obtener valores del usuario para esta dimensión
                    user_vals_raw = {k: v for k, v in data.patient_subdimensions_scores.items() if k.startswith(dim + "_")}
                    
                    # Reordenar columnas según el número de eje (1-5)
                    columns_with_eje = [(col, get_eje_number(col)) for col in df_dim.columns]
                    columns_sorted = sorted(columns_with_eje, key=lambda x: x[1])
                    
                    # Crear diccionario de renombrado usando el diccionario de nombres
                    rename_dict = {}
                    user_vals_ordered = {}
                    
                    for col, eje_num in columns_sorted:
                        # Remover el prefijo de la dimensión para obtener solo la parte del eje
                        subdim_suffix = col.replace(dim + "_", "")
                        display_name = get_display_name(dim, subdim_suffix)
                        rename_dict[col] = display_name
                        
                        # Mapear valores del usuario
                        if col in user_vals_raw:
                            user_vals_ordered[display_name] = user_vals_raw[col]
                    
                    # Aplicar renombrado y reordenamiento
                    df_dim_renamed = df_dim[[col for col, _ in columns_sorted]].rename(columns=rename_dict)
                    
                    # Colores diferentes para cada dimensión
                    colors = ["blue", "red", "green", "orange", "purple"]
                    cmaps = ["Reds", "Blues", "Greens", "Oranges", "Purples"]
                    user_color = colors[idx % len(colors)]
                    cmap = cmaps[idx % len(cmaps)]
                    
                    st.markdown(f"### {dim.replace('_', ' ').title()}")
                    plot_polar_chart(df_dim_renamed, dim, user_vals_ordered, user_color, cmap)
                else:
                    st.info(f"No hay subdimensiones disponibles para {dim}")

    # --- Contenido de la pestaña 3 ---
    with tab3:
        st.write("Contenido de la pestaña 3")
        #eventualmente, quizá, dar detalle por pregunta

    
    # Análisis LLM
    if "patient_answers" not in st.session_state:
        patient_answers = fetch_patient_answers(id, subtest)
        st.session_state.patient_answers = patient_answers
    patient_answers = st.session_state.patient_answers

    # Crear prompt para LLM (función sencilla o omitir si es complejo)
    subtest_prompt_for_llm = set_prompt_comorbilidad_tp(
        data.dict_percentiles_dimensions,
        data.dict_percentiles_subdimensions,
        data.dimensions_percentiles_by_demographics_group,
        patient_answers,
        data.patient_demographics)

    show_llm_response(subtest, id, data, subtest_prompt_for_llm)

def create_unified_3d_plot(disorders: list, top_3_dims: list, data) -> go.Figure:
    """Crea una gráfica 3D unificada mostrando todas las nubes de trastornos y el punto del usuario."""
    fig = go.Figure()
    
    # Colores para cada trastorno (más opacos para mayor visibilidad)
    colors = ['rgba(255, 0, 0, 0.4)', 'rgba(0, 255, 0, 0.4)', 'rgba(0, 0, 255, 0.4)', 
              'rgba(255, 165, 0, 0.4)', 'rgba(128, 0, 128, 0.4)', 'rgba(255, 192, 203, 0.4)',
              'rgba(0, 255, 255, 0.4)', 'rgba(255, 255, 0, 0.4)']
    
    # Obtener percentiles del usuario para las 3 dimensiones
    user_coords = [
        data.dict_percentiles_dimensions.get(dim, 50) for dim in top_3_dims[:3]
    ]
    
    # Procesar cada trastorno
    for idx, disorder in enumerate(disorders):
        disorder_color = colors[idx % len(colors)]
        
        # Mapear dimensiones del trastorno a las 3 dimensiones principales
        real_dims = []
        dim_conditions = {}
        
        for dim_name, condition in disorder["dimensiones"]:
            dim_normalized = normalize_dimension_name(dim_name)
            for top_dim in top_3_dims:
                if normalize_dimension_name(top_dim) == dim_normalized:
                    if top_dim not in real_dims:
                        real_dims.append(top_dim)
                        dim_conditions[top_dim] = condition
                    break
        
        # Identificar qué dimensiones del trastorno están definidas (en top_3_dims)
        defined_dims = set()
        for dim_name, _ in disorder["dimensiones"]:
            dim_normalized = normalize_dimension_name(dim_name)
            for top_dim in top_3_dims[:3]:
                if normalize_dimension_name(top_dim) == dim_normalized:
                    defined_dims.add(top_dim)
                    break
        
        # Generar nube de puntos (más puntos para nubes más densas y visibles)
        n_points = 2000
        cloud_x, cloud_y, cloud_z = [], [], []
        
        # Procesar cada una de las 3 dimensiones principales en orden
        for dim_idx, dim in enumerate(top_3_dims[:3]):
            is_defined = dim in defined_dims
            
            if is_defined:
                # Dimensión definida: usar la condición del trastorno
                condition = dim_conditions.get(dim, "> a 50")
                
                if ">" in condition:
                    threshold = float(re.search(r'(\d+)', condition).group(1))
                    mean = (threshold + 100) / 2
                    std = (100 - threshold) / 3
                    points = np.random.normal(mean, std, n_points)
                    points = np.clip(points, threshold, 100)
                elif "<" in condition:
                    threshold = float(re.search(r'(\d+)', condition).group(1))
                    mean = threshold / 2
                    std = threshold / 3
                    points = np.random.normal(mean, std, n_points)
                    points = np.clip(points, 0, threshold)
                else:
                    points = np.random.uniform(40, 60, n_points)
            else:
                # Dimensión NO definida en el trastorno
                if disorder['num_dims'] == 2:
                    # Trastorno 2D: crear cilindro extendiendo esta dimensión en todo el rango
                    points = np.random.uniform(0, 100, n_points)
                else:
                    # Trastorno 3D pero esta dimensión no está definida: usar default neutral
                    points = np.random.uniform(40, 60, n_points)
            
            # Asignar a la coordenada correspondiente
            if dim_idx == 0:
                cloud_x = points
            elif dim_idx == 1:
                cloud_y = points
            elif dim_idx == 2:
                cloud_z = points
        
        # Agregar nube del trastorno
        fig.add_trace(go.Scatter3d(
            x=cloud_x,
            y=cloud_y,
            z=cloud_z,
            mode='markers',
            marker=dict(
                size=6,
                color=disorder_color,
                opacity=0.7,
                line=dict(width=0.5, color='rgba(0,0,0,0.1)')
            ),
            name=disorder['name'].replace('_', ' ').title()
        ))
    
    # Agregar punto del usuario (solo una vez)
    fig.add_trace(go.Scatter3d(
        x=[user_coords[0]],
        y=[user_coords[1]],
        z=[user_coords[2]],
        mode='markers',
        marker=dict(
            size=12,
            color='blue',
            symbol='diamond',
            line=dict(color='darkblue', width=2)
        ),
        name="Tu posición"
    ))
    
    fig.update_layout(
        title="Análisis 3D: Trastornos de Personalidad",
        scene=dict(
            xaxis_title=top_3_dims[0].replace("_", " ").title() + " (Percentil)",
            yaxis_title=top_3_dims[1].replace("_", " ").title() + " (Percentil)",
            zaxis_title=top_3_dims[2].replace("_", " ").title() + " (Percentil)",
            xaxis=dict(range=[0, 100]),
            yaxis=dict(range=[0, 100]),
            zaxis=dict(range=[0, 100])
        ),
        height=700
    )
    
    return fig

def create_unified_2d_plot(disorders: list, top_3_dims: list, data) -> go.Figure:
    """Crea una gráfica 2D unificada mostrando todas las nubes de trastornos y el punto del usuario."""
    fig = go.Figure()
    
    # Colores para cada trastorno (más opacos para mayor visibilidad)
    colors = ['rgba(255, 0, 0, 0.5)', 'rgba(0, 255, 0, 0.5)', 'rgba(0, 0, 255, 0.5)', 
              'rgba(255, 165, 0, 0.5)', 'rgba(128, 0, 128, 0.5)', 'rgba(255, 192, 203, 0.5)',
              'rgba(0, 255, 255, 0.5)', 'rgba(255, 255, 0, 0.5)']
    
    # Obtener percentiles del usuario para las 2 dimensiones
    user_coords = [
        data.dict_percentiles_dimensions.get(dim, 50) for dim in top_3_dims[:2]
    ]
    
    # Procesar cada trastorno
    for idx, disorder in enumerate(disorders):
        disorder_color = colors[idx % len(colors)]
        
        # Mapear dimensiones del trastorno a las 2 dimensiones principales
        real_dims = []
        dim_conditions = {}
        
        for dim_name, condition in disorder["dimensiones"]:
            dim_normalized = normalize_dimension_name(dim_name)
            for top_dim in top_3_dims:
                if normalize_dimension_name(top_dim) == dim_normalized:
                    if top_dim not in real_dims:
                        real_dims.append(top_dim)
                        dim_conditions[top_dim] = condition
                    break
        
        # Completar con las restantes de top_3_dims si es necesario
        for dim in top_3_dims[:2]:
            if dim not in real_dims:
                real_dims.append(dim)
                if dim not in dim_conditions:
                    dim_conditions[dim] = "> a 50"
        
        # Asegurar orden correcto
        ordered_dims = []
        for dim in top_3_dims[:2]:
            if dim in real_dims:
                ordered_dims.append(dim)
            else:
                ordered_dims.append(dim)
        
        # Generar nube de puntos (más puntos para nubes más densas y visibles)
        n_points = 1500
        cloud_x, cloud_y = [], []
        
        for dim_idx, dim in enumerate(ordered_dims[:2]):
            condition = dim_conditions.get(dim, "> a 50")
            
            if ">" in condition:
                threshold = float(re.search(r'(\d+)', condition).group(1))
                mean = (threshold + 100) / 2
                std = (100 - threshold) / 3
                points = np.random.normal(mean, std, n_points)
                points = np.clip(points, threshold, 100)
            elif "<" in condition:
                threshold = float(re.search(r'(\d+)', condition).group(1))
                mean = threshold / 2
                std = threshold / 3
                points = np.random.normal(mean, std, n_points)
                points = np.clip(points, 0, threshold)
            else:
                points = np.random.uniform(40, 60, n_points)
            
            if dim_idx == 0:
                cloud_x = points
            elif dim_idx == 1:
                cloud_y = points
        
        # Agregar nube del trastorno
        fig.add_trace(go.Scatter(
            x=cloud_x,
            y=cloud_y,
            mode='markers',
            marker=dict(
                size=8,
                color=disorder_color,
                opacity=0.7,
                line=dict(width=0.5, color='rgba(0,0,0,0.1)')
            ),
            name=disorder['name'].replace('_', ' ').title()
        ))
    
    # Agregar punto del usuario (solo una vez)
    fig.add_trace(go.Scatter(
        x=[user_coords[0]],
        y=[user_coords[1]],
        mode='markers',
        marker=dict(
            size=15,
            color='blue',
            symbol='diamond',
            line=dict(color='darkblue', width=2)
        ),
        name="Tu posición"
    ))
    
    fig.update_layout(
        title="Análisis 2D: Trastornos de Personalidad",
        xaxis_title=top_3_dims[0].replace("_", " ").title() + " (Percentil)",
        yaxis_title=top_3_dims[1].replace("_", " ").title() + " (Percentil)",
        xaxis=dict(range=[0, 100]),
        yaxis=dict(range=[0, 100]),
        height=600
    )
    
    return fig

def create_3d_disorder_plot(disorder: dict, top_3_dims: list, data) -> go.Figure:
    """Crea una gráfica 3D mostrando la nube del trastorno y el punto del usuario."""
    # Mapear nombres normalizados a nombres reales de top_3_dims
    dim_mapping = {normalize_dimension_name(d): d for d in top_3_dims}
    
    # Obtener las dimensiones del trastorno y mapearlas a nombres reales
    real_dims = []
    dim_conditions = {}  # Guardar condiciones por dimensión real
    
    for dim_name, condition in disorder["dimensiones"]:
        dim_normalized = normalize_dimension_name(dim_name)
        # Buscar en top_3_dims cuál corresponde
        for top_dim in top_3_dims:
            if normalize_dimension_name(top_dim) == dim_normalized:
                if top_dim not in real_dims:
                    real_dims.append(top_dim)
                    dim_conditions[top_dim] = condition
                break
    
    # Si no tenemos 3 dimensiones, usar las primeras 3 de top_3_dims
    if len(real_dims) < 3:
        for dim in top_3_dims:
            if dim not in real_dims and len(real_dims) < 3:
                real_dims.append(dim)
                if dim not in dim_conditions:
                    dim_conditions[dim] = "> a 70"  # Default
    
    # Obtener percentiles del usuario para estas dimensiones
    user_coords = [
        data.dict_percentiles_dimensions.get(dim, 50) for dim in real_dims[:3]
    ]
    
    # Crear nube de puntos para el trastorno
    n_points = 1000
    cloud_x, cloud_y, cloud_z = [], [], []
    
    # Generar puntos según las condiciones de cada dimensión
    for idx, dim in enumerate(real_dims[:3]):
        condition = dim_conditions.get(dim, "> a 70")
        
        # Parsear condición
        if ">" in condition:
            threshold = float(re.search(r'(\d+)', condition).group(1))
            # Generar puntos en el rango [threshold, 100] con distribución normal
            mean = (threshold + 100) / 2
            std = (100 - threshold) / 3
            points = np.random.normal(mean, std, n_points)
            points = np.clip(points, threshold, 100)
        elif "<" in condition:
            threshold = float(re.search(r'(\d+)', condition).group(1))
            # Generar puntos en el rango [0, threshold] con distribución normal
            mean = threshold / 2
            std = threshold / 3
            points = np.random.normal(mean, std, n_points)
            points = np.clip(points, 0, threshold)
        else:
            # Default: rango medio
            points = np.random.uniform(40, 60, n_points)
        
        if idx == 0:
            cloud_x = points
        elif idx == 1:
            cloud_y = points
        elif idx == 2:
            cloud_z = points
    
    # Crear figura 3D
    fig = go.Figure()
    
    # Agregar nube de puntos del trastorno
    fig.add_trace(go.Scatter3d(
        x=cloud_x,
        y=cloud_y,
        z=cloud_z,
        mode='markers',
        marker=dict(
            size=3,
            color='rgba(255, 0, 0, 0.1)',
            opacity=0.3
        ),
        name=f"Nube diagnóstica: {disorder['name'].replace('_', ' ').title()}"
    ))
    
    # Agregar punto del usuario
    fig.add_trace(go.Scatter3d(
        x=[user_coords[0]],
        y=[user_coords[1]],
        z=[user_coords[2]],
        mode='markers',
        marker=dict(
            size=10,
            color='blue',
            symbol='diamond'
        ),
        name="Tu posición"
    ))
    
    fig.update_layout(
        title=f"Análisis 3D: {disorder['name'].replace('_', ' ').title()}",
        scene=dict(
            xaxis_title=real_dims[0].replace("_", " ").title(),
            yaxis_title=real_dims[1].replace("_", " ").title(),
            zaxis_title=real_dims[2].replace("_", " ").title(),
            xaxis=dict(range=[0, 100]),
            yaxis=dict(range=[0, 100]),
            zaxis=dict(range=[0, 100])
        ),
        height=600
    )
    
    return fig

def create_2d_disorder_plot(disorder: dict, top_3_dims: list, data) -> go.Figure:
    """Crea una gráfica 2D mostrando la nube del trastorno y el punto del usuario."""
    # Mapear nombres normalizados a nombres reales de top_3_dims
    dim_mapping = {normalize_dimension_name(d): d for d in top_3_dims}
    
    # Obtener las dimensiones del trastorno y mapearlas a nombres reales
    real_dims = []
    dim_conditions = {}  # Guardar condiciones por dimensión real
    
    for dim_name, condition in disorder["dimensiones"]:
        dim_normalized = normalize_dimension_name(dim_name)
        # Buscar en top_3_dims cuál corresponde
        for top_dim in top_3_dims:
            if normalize_dimension_name(top_dim) == dim_normalized:
                if top_dim not in real_dims:
                    real_dims.append(top_dim)
                    dim_conditions[top_dim] = condition
                break
    
    # Si no tenemos 2 dimensiones, usar las primeras 2 de top_3_dims
    if len(real_dims) < 2:
        for dim in top_3_dims:
            if dim not in real_dims and len(real_dims) < 2:
                real_dims.append(dim)
                if dim not in dim_conditions:
                    dim_conditions[dim] = "> a 70"  # Default
    
    # Obtener percentiles del usuario para estas dimensiones
    user_coords = [
        data.dict_percentiles_dimensions.get(dim, 50) for dim in real_dims[:2]
    ]
    
    # Crear nube de puntos para el trastorno
    n_points = 500
    cloud_x, cloud_y = [], []
    
    # Generar puntos según las condiciones de cada dimensión
    for idx, dim in enumerate(real_dims[:2]):
        condition = dim_conditions.get(dim, "> a 70")
        
        # Parsear condición
        if ">" in condition:
            threshold = float(re.search(r'(\d+)', condition).group(1))
            # Generar puntos en el rango [threshold, 100] con distribución normal
            mean = (threshold + 100) / 2
            std = (100 - threshold) / 3
            points = np.random.normal(mean, std, n_points)
            points = np.clip(points, threshold, 100)
        elif "<" in condition:
            threshold = float(re.search(r'(\d+)', condition).group(1))
            # Generar puntos en el rango [0, threshold] con distribución normal
            mean = threshold / 2
            std = threshold / 3
            points = np.random.normal(mean, std, n_points)
            points = np.clip(points, 0, threshold)
        else:
            # Default: rango medio
            points = np.random.uniform(40, 60, n_points)
        
        if idx == 0:
            cloud_x = points
        elif idx == 1:
            cloud_y = points
    
    # Crear figura 2D
    fig = go.Figure()
    
    # Agregar nube de puntos del trastorno
    fig.add_trace(go.Scatter(
        x=cloud_x,
        y=cloud_y,
        mode='markers',
        marker=dict(
            size=5,
            color='rgba(255, 0, 0, 0.2)',
            opacity=0.4
        ),
        name=f"Área diagnóstica: {disorder['name'].replace('_', ' ').title()}"
    ))
    
    # Agregar punto del usuario
    fig.add_trace(go.Scatter(
        x=[user_coords[0]],
        y=[user_coords[1]],
        mode='markers',
        marker=dict(
            size=15,
            color='blue',
            symbol='diamond'
        ),
        name="Tu posición"
    ))
    
    fig.update_layout(
        title=f"Análisis 2D: {disorder['name'].replace('_', ' ').title()}",
        xaxis_title=real_dims[0].replace("_", " ").title() + " (Percentil)",
        yaxis_title=real_dims[1].replace("_", " ").title() + " (Percentil)",
        xaxis=dict(range=[0, 100]),
        yaxis=dict(range=[0, 100]),
        height=500
    )
    
    return fig
