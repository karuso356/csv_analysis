import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Data Playground Pro", layout="wide", page_icon="📊")

st.title("📊 Data Playground Pro")
st.markdown("Sube, limpia y explora tus datos de forma interactiva.")

# --------------------------------------------------------
# CARGA Y ESTADO INICIAL
# --------------------------------------------------------
file = st.file_uploader("Sube tu archivo CSV", type=["csv"])

if file:
    # Guardamos el dataframe en el 'session_state' para que no se resetee
    if 'df' not in st.session_state or st.sidebar.button("🔄 Recargar archivo original"):
        st.session_state.df = pd.read_csv(file)
        st.success("¡Archivo cargado con éxito!")

    # Usamos st.session_state.df en lugar de df directamente
    df = st.session_state.df

    # --- PESTAÑAS PARA ORGANIZAR LA UI ---
    tab_info, tab_clean, tab_viz = st.tabs(["📌 Información", "🧹 Limpieza", "📊 Visualización"])

    # --------------------------------------------------------
    # TAB 1: INFORMACIÓN BÁSICA
    # --------------------------------------------------------
    with tab_info:
        st.subheader("📁 Vista previa y estadísticas")
        st.dataframe(df.head(10), use_container_width=True)
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Filas", df.shape[0])
        col2.metric("Columnas", df.shape[1])
        col3.metric("Nulos totales", df.isnull().sum().sum())
        
        with st.expander("Ver tipos de datos y descripción"):
            st.write(df.dtypes.to_frame(name="Tipo de Dato"))
            st.write(df.describe(include='all'))

    # --------------------------------------------------------
    # TAB 2: LIMPIEZA DE DATOS (PERSISTENTE)
    # --------------------------------------------------------
    with tab_clean:
        st.subheader("🧹 Herramientas de Limpieza")
        c1, c2 = st.columns(2)
        
        if c1.button("❌ Eliminar filas con nulos"):
            st.session_state.df = df.dropna()
            st.rerun() # Recargamos para actualizar todas las pestañas

        if c2.button("👯 Eliminar duplicados"):
            st.session_state.df = df.drop_duplicates()
            st.rerun()

    # --------------------------------------------------------
    # TAB 3: VISUALIZACIÓN Y FILTROS
    # --------------------------------------------------------
    with tab_viz:
        st.subheader("📈 Explorador Gráfico")
        
        # Filtro Global que afecta a los gráficos
        numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

        with st.sidebar:
            st.header("⚙️ Configuración de Filtros")
            if numeric_cols:
                col_filter = st.selectbox("Filtrar datos por:", numeric_cols)
                min_v, max_v = float(df[col_filter].min()), float(df[col_filter].max())
                range_vals = st.slider("Rango de valores:", min_v, max_v, (min_v, max_v))
                # Aplicamos el filtro
                df_filtered = df[(df[col_filter] >= range_vals[0]) & (df[col_filter] <= range_vals[1])]
            else:
                df_filtered = df

        # Selección de Gráfico
        chart_type = st.radio("Tipo de gráfico:", ["Histograma", "Barras", "Dispersión"], horizontal=True)

        if chart_type == "Histograma" and numeric_cols:
            col = st.selectbox("Eje X:", numeric_cols)
            fig = px.histogram(df_filtered, x=col, color_discrete_sequence=['#ff4b4b'], marginal="box")
            st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Barras" and categorical_cols:
            col = st.selectbox("Categoría:", categorical_cols)
            counts = df_filtered[col].value_counts().reset_index()
            counts.columns = [col, 'Cantidad']
            fig = px.bar(counts, x=col, y='Cantidad', text_auto=True)
            st.plotly_chart(fig, use_container_width=True)

        elif chart_type == "Dispersión" and len(numeric_cols) >= 2:
            cx = st.selectbox("Eje X:", numeric_cols, index=0)
            cy = st.selectbox("Eje Y:", numeric_cols, index=min(1, len(numeric_cols)-1))
            fig = px.scatter(df_filtered, x=cx, y=cy, hover_data=categorical_cols, trendline="ols")
            st.plotly_chart(fig, use_container_width=True)

else:
    st.info("👋 Bienvenid@. Por favor, sube un archivo CSV en la barra lateral o aquí arriba para empezar.")