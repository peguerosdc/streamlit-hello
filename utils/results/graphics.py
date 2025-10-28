import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde
import streamlit as st


#graficación
def auto_fontsize(fig, base=12):
    """
    Ajusta los tamaños de letra según el tamaño de la figura.
    base: tamaño base para un figsize=(6,6)
    """
    w, h = fig.get_size_inches()
    scale = min(w, h) / 6   # 6 es nuestro tamaño de referencia
    return base * scale

def plot_polar_chart(df: pd.DataFrame, dim: str, user_vals: dict, user_color: str = "blue", cmap: str = "Reds"):
    """
    df: pd.DataFrame = dataframe with users as rows, subdimensions as colums and avg_score as values (data table previously filtered by demographics and pivoted)
    dim: str = dimension to plot
    user_vals: dict = dictionary with the scores of the subdimensions
    user_color: str = color of the user
    cmap: str = color map
    """
    user_serie = pd.Series(user_vals)  
    user_vals = user_serie.tolist()
    # Subdimensiones = todas las columnas excepto el id
    subdims = [c for c in df.columns if c != 'id']
    n = len(subdims)
    
    # Verificar si hay subdimensiones para graficar
    if n == 0:
        st.warning("⚠️ **No hay subdimensiones disponibles para mostrar en la gráfica polar.**")
        return
    
    # Verificar si hay datos de población
    has_population_data = len(df) > 0

    # Ángulos para cada subdimensión (cerrando el polígono)
    angles = np.linspace(0, 2*np.pi, n, endpoint=False)

    # --- Graficamos ---
    fig, ax = plt.subplots(subplot_kw={'projection': 'polar'}, figsize=(4,4))

    fontsize = auto_fontsize(fig, base=12)
    ax.tick_params(axis='both', which='major', labelsize=fontsize)

    # Solo mostrar KDE y densidad si hay datos de población
    if has_population_data:
        # Transformamos a coordenadas polares (theta, r)
        theta_list = []
        r_list = []
        for i, col in enumerate(subdims):
            theta_vals = np.repeat(angles[i], df.shape[0])
            r_vals = df[col].values
            theta_list.append(theta_vals)
            r_list.append(r_vals)

        theta = np.concatenate(theta_list)
        r = np.concatenate(r_list)

        # --- KDE en coordenadas polares ---
        # (Para distribuciones suaves; si prefieres histograma, cambiamos esto)
        xy = np.vstack([theta, r])
        kde = gaussian_kde(xy)
        # Creamos grilla
        theta_grid = np.linspace(0, 2*np.pi, 300)
        r_grid = np.linspace(0, r.max() * 1.05, 200)
        T, R = np.meshgrid(theta_grid, r_grid)
        densidad = kde(np.vstack([T.ravel(), R.ravel()])).reshape(T.shape)

        pc = ax.pcolormesh(T, R, densidad, shading='auto', cmap=cmap)
        ax.set_ylim(0, r.max()*1.25)
    else:
        # Si no hay datos de población, establecer límites basados en los valores del usuario
        max_user_val = max(user_vals) if user_vals else 10
        ax.set_ylim(0, max_user_val*1.25)

    # Aclarar borde exterior
    ax.spines['polar'].set_edgecolor('gray')
    ax.spines['polar'].set_alpha(0.2)

    # Añadimos ejes / etiquetas
    ax.set_xticks(angles)
    dim_str = dim + "_"
    
    # Solo mostrar percentiles si hay datos de población
    if has_population_data:
        ax.set_xticklabels([c.replace(dim_str, "").replace("_"," ").title() + f'\n ({len(df[df[c] <= user_serie[c]]) / len(df) * 100:.1f}%)' for c in subdims],
        fontsize=fontsize/2)
    else:
        ax.set_xticklabels([c.replace(dim_str, "").replace("_"," ").title() for c in subdims],
        fontsize=fontsize/2)

    # Opción: línea del usuario
    if len(subdims) > 0 and len(user_vals) > 0:
        user_vals += [user_vals[0]]   # cerrar
        angles_full = np.concatenate([angles, [angles[0]]])
        ax.plot(angles_full, user_vals, color=user_color, linewidth=2)

    #fig.colorbar(pc, ax=ax, label='Densidad')
    st.pyplot(fig)
    
    # Mostrar warning si no hay datos de población
    if not has_population_data:
        st.warning("⚠️ **No se pueden calcular percentiles sin datos de población para comparar.** Los resultados mostrados representan únicamente los valores del paciente evaluado.")
