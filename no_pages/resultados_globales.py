import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from utils.initialize import initialize_page
from utils.dependencies import get_supabase
from utils.results.llm_analysis import set_prompt_global_result, show_global_llm_response, fetch_all_percentiles_from_db, fetch_intelligence_score

section_name = "resultados_globales"

def create_percentiles_heatmap(percentiles_data: dict):
    """Crea un heatmap con todos los percentiles de dimensiones de todos los subtests."""
    # Preparar datos para el heatmap
    heatmap_data = []
    
    for subtest, data in percentiles_data.items():
        dim_percentiles = data.get("dimensions", {})
        if isinstance(dim_percentiles, dict):
            # Si es un diccionario simple (no tiene casos)
            for dim, perc in dim_percentiles.items():
                if isinstance(perc, (int, float)):
                    heatmap_data.append({
                        "Subtest": subtest.replace("_", " ").title(),
                        "Dimensión": dim.replace("_", " ").title(),
                        "Percentil": perc
                    })
                elif isinstance(perc, dict):
                    # Si tiene casos (como criterios_diagnosticos)
                    for case, case_perc in perc.items():
                        if isinstance(case_perc, (int, float)):
                            heatmap_data.append({
                                "Subtest": subtest.replace("_", " ").title(),
                                "Dimensión": f"{dim.replace('_', ' ').title()} ({case})",
                                "Percentil": case_perc
                            })
    
    if not heatmap_data:
        return None
    
    df = pd.DataFrame(heatmap_data)
    
    # Crear matriz pivotada
    pivot_df = df.pivot(index="Dimensión", columns="Subtest", values="Percentil")
    
    # Crear heatmap
    fig = px.imshow(
        pivot_df,
        labels=dict(x="Subtest", y="Dimensión", color="Percentil"),
        color_continuous_scale="RdYlGn_r",  # Rojo (alto) a Verde (bajo) invertido
        aspect="auto",
        title="Mapa de Calor: Percentiles de Dimensiones por Subtest"
    )
    
    fig.update_layout(height=max(400, len(pivot_df) * 30))
    return fig

def create_comparative_bar_chart(percentiles_data: dict):
    """Crea una gráfica de barras comparando los percentiles principales de cada subtest."""
    # Seleccionar las dimensiones principales de cada subtest
    main_dimensions = {
        "factores_agudizantes_y_atenuantes": ["agudizante", "atenuante"],
        "comorbilidad_tp": ["afectividad_negativa", "deshinibicion", "antagonismo", "desapego", "psicoticismo"],
        "criterios_diagnosticos": ["tdah"],  # Ajustar según tus dimensiones reales
    }
    
    bar_data = []
    for subtest, dims in main_dimensions.items():
        if subtest in percentiles_data:
            dim_percentiles = percentiles_data[subtest].get("dimensions", {})
            for dim in dims:
                if dim in dim_percentiles:
                    perc = dim_percentiles[dim]
                    if isinstance(perc, (int, float)):
                        bar_data.append({
                            "Subtest": subtest.replace("_", " ").title(),
                            "Dimensión": dim.replace("_", " ").title(),
                            "Percentil": perc
                        })
    
    if not bar_data:
        return None
    
    df = pd.DataFrame(bar_data)
    
    fig = px.bar(
        df,
        x="Subtest",
        y="Percentil",
        color="Dimensión",
        barmode="group",
        title="Comparación de Percentiles Principales por Subtest",
        labels={"Percentil": "Percentil (%)", "Subtest": "Subtest"}
    )
    
    fig.update_layout(height=500)
    return fig

def create_radar_chart(percentiles_data: dict):
    """Crea una gráfica de radar (spider) con las dimensiones principales de todos los subtests."""
    # Seleccionar dimensiones clave para el radar
    key_dimensions = {
        "factores_agudizantes_y_atenuantes": ["agudizante", "atenuante"],
        "comorbilidad_tp": ["afectividad_negativa", "deshinibicion", "antagonismo", "desapego", "psicoticismo"],
    }
    
    radar_data = {}
    for subtest, dims in key_dimensions.items():
        if subtest in percentiles_data:
            dim_percentiles = percentiles_data[subtest].get("dimensions", {})
            for dim in dims:
                if dim in dim_percentiles:
                    perc = dim_percentiles[dim]
                    if isinstance(perc, (int, float)):
                        dim_name = f"{subtest.replace('_', ' ').title()}: {dim.replace('_', ' ').title()}"
                        radar_data[dim_name] = perc
    
    if not radar_data:
        return None
    
    # Crear gráfica de radar
    categories = list(radar_data.keys())
    values = list(radar_data.values())
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Tu Perfil',
        line_color='blue'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title="Perfil Completo: Gráfica de Radar",
        height=600
    )
    
    return fig

def create_scatter_matrix(percentiles_data: dict):
    """Crea una matriz de dispersión mostrando relaciones entre dimensiones clave."""
    # Seleccionar dimensiones para la matriz de dispersión
    selected_dims = {}
    
    for subtest, data in percentiles_data.items():
        dim_percentiles = data.get("dimensions", {})
        if subtest == "factores_agudizantes_y_atenuantes":
            if "agudizante" in dim_percentiles and isinstance(dim_percentiles["agudizante"], (int, float)):
                selected_dims["Factores Agudizantes"] = dim_percentiles["agudizante"]
            if "atenuante" in dim_percentiles and isinstance(dim_percentiles["atenuante"], (int, float)):
                selected_dims["Factores Atenuantes"] = dim_percentiles["atenuante"]
        elif subtest == "comorbilidad_tp":
            for dim in ["afectividad_negativa", "deshinibicion", "antagonismo"]:
                if dim in dim_percentiles and isinstance(dim_percentiles[dim], (int, float)):
                    selected_dims[dim.replace("_", " ").title()] = dim_percentiles[dim]
    
    if len(selected_dims) < 2:
        return None
    
    # Crear DataFrame
    df = pd.DataFrame([selected_dims])
    
    # Crear matriz de dispersión
    fig = px.scatter_matrix(
        df,
        dimensions=list(selected_dims.keys()),
        title="Matriz de Dispersión: Relaciones entre Dimensiones",
        height=600
    )
    
    return fig

def create_summary_statistics(percentiles_data: dict):
    """Crea estadísticas resumidas de los percentiles."""
    all_percentiles = []
    
    for subtest, data in percentiles_data.items():
        dim_percentiles = data.get("dimensions", {})
        for dim, perc in dim_percentiles.items():
            if isinstance(perc, (int, float)):
                all_percentiles.append(perc)
            elif isinstance(perc, dict):
                for case_perc in perc.values():
                    if isinstance(case_perc, (int, float)):
                        all_percentiles.append(case_perc)
    
    if not all_percentiles:
        return None
    
    stats = {
        "Promedio": np.mean(all_percentiles),
        "Mediana": np.median(all_percentiles),
        "Mínimo": np.min(all_percentiles),
        "Máximo": np.max(all_percentiles),
        "Desviación Estándar": np.std(all_percentiles)
    }
    
    return stats

def resultados_globales():
    id = st.session_state.test_id   
    section_name = "resultados_globales"
    st.set_page_config(layout="wide")
    initialize_page(section_name)
    st.session_state["subtest"] = "resultados_globales"
    
    st.title("📊 Resultados Globales")
    st.divider()
    
    # Asegurar que los percentiles estén calculados para todos los subtests completados
    from utils.results.post_test_results import ensure_percentiles_calculated_for_all_completed_subtests
    with st.spinner("Calculando percentiles para subtests completados..."):
        percentiles_status = ensure_percentiles_calculated_for_all_completed_subtests(id)
    
    # Obtener datos de percentiles de todos los subtests
    percentiles_data = fetch_all_percentiles_from_db(id)
    intelligence_score = fetch_intelligence_score(id)
    
    # Debug: mostrar qué se obtuvo
    if st.sidebar.checkbox("🔍 Mostrar debug de percentiles", value=False):
        st.sidebar.write("**Percentiles obtenidos:**")
        st.sidebar.json(percentiles_data)
        st.sidebar.write(f"**Número de subtests:** {len(percentiles_data)}")
        if percentiles_data:
            for subtest, data in percentiles_data.items():
                dims = data.get("dimensions", {})
                st.sidebar.write(f"- {subtest}: {len(dims)} dimensiones")
    
    # Crear pestañas para organizar las visualizaciones
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📈 Resumen Visual", 
        "🔥 Mapa de Calor", 
        "📊 Comparación de Barras",
        "🕸️ Gráfica de Radar",
        "🤖 Análisis LLM"
    ])
    
    # Tab 1: Resumen Visual
    with tab1:
        st.markdown("### 📊 Estadísticas Resumidas")
        
        # Mostrar información sobre qué subtests tienen percentiles
        if not percentiles_data:
            st.warning("⚠️ **No se encontraron percentiles guardados en la base de datos.**")
            st.info("""
            **¿Por qué no hay percentiles?**
            
            Los percentiles se calculan y guardan automáticamente cuando visitas las páginas de resultados individuales de cada subtest:
            - 📊 Resultados de Factores Agudizantes y Atenuantes
            - 📊 Resultados de Comorbilidad TP
            - 📊 Resultados de Criterios Diagnósticos
            
            **Solución:** Visita primero las páginas de resultados de los subtests que hayas completado para que se calculen y guarden los percentiles.
            """)
        elif percentiles_data:
            stats = create_summary_statistics(percentiles_data)
            if stats:
                col1, col2, col3, col4, col5 = st.columns(5)
                with col1:
                    st.metric("Promedio", f"{stats['Promedio']:.1f}%")
                with col2:
                    st.metric("Mediana", f"{stats['Mediana']:.1f}%")
                with col3:
                    st.metric("Mínimo", f"{stats['Mínimo']:.1f}%")
                with col4:
                    st.metric("Máximo", f"{stats['Máximo']:.1f}%")
                with col5:
                    st.metric("Desv. Estándar", f"{stats['Desviación Estándar']:.1f}%")
            
            if intelligence_score is not None:
                st.markdown("---")
                st.markdown("### 🧠 Score de Inteligencia")
                st.metric("Nivel Estimado", f"{intelligence_score}/15")
            
            st.markdown("---")
            st.markdown("### 📊 Distribución de Percentiles")
            
            # Crear histograma de todos los percentiles
            all_percentiles = []
            for subtest, data in percentiles_data.items():
                dim_percentiles = data.get("dimensions", {})
                for dim, perc in dim_percentiles.items():
                    if isinstance(perc, (int, float)):
                        all_percentiles.append(perc)
                    elif isinstance(perc, dict):
                        for case_perc in perc.values():
                            if isinstance(case_perc, (int, float)):
                                all_percentiles.append(case_perc)
            
            if all_percentiles:
                df_percentiles = pd.DataFrame({"Percentil": all_percentiles})
                fig = px.histogram(
                    df_percentiles,
                    x="Percentil",
                    nbins=20,
                    title="Distribución de Todos los Percentiles",
                    labels={"Percentil": "Percentil (%)", "count": "Frecuencia"}
                )
                fig.add_vline(
                    x=np.mean(all_percentiles),
                    line_dash="dash",
                    line_color="red",
                    annotation_text=f"Promedio: {np.mean(all_percentiles):.1f}%"
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No hay datos de percentiles disponibles aún.")
    
    # Tab 2: Mapa de Calor
    with tab2:
        st.markdown("### 🔥 Mapa de Calor: Percentiles por Subtest")
        if percentiles_data:
            fig = create_percentiles_heatmap(percentiles_data)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No hay suficientes datos para crear el mapa de calor.")
        else:
            st.info("No hay datos de percentiles disponibles aún.")
    
    # Tab 3: Comparación de Barras
    with tab3:
        st.markdown("### 📊 Comparación de Percentiles Principales")
        if percentiles_data:
            fig = create_comparative_bar_chart(percentiles_data)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No hay suficientes datos para crear la comparación.")
        else:
            st.warning("⚠️ No hay datos de percentiles disponibles. Visita primero las páginas de resultados individuales de los subtests completados.")
    
    # Tab 4: Gráfica de Radar
    with tab4:
        st.markdown("### 🕸️ Perfil Completo: Gráfica de Radar")
        if percentiles_data:
            fig = create_radar_chart(percentiles_data)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No hay suficientes datos para crear la gráfica de radar.")
        else:
            st.warning("⚠️ No hay datos de percentiles disponibles. Visita primero las páginas de resultados individuales de los subtests completados.")
    
    # Tab 5: Análisis LLM
    with tab5:
        # Generar el prompt usando la nueva función que obtiene datos de la BD
        prompt = set_prompt_global_result(id)
        
        # Mostrar el análisis global (genera y guarda si no existe)
        show_global_llm_response(id, {}, prompt)