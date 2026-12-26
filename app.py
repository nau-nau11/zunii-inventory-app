import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from database import get_connection, init_db
from logic import (
    registrar_jean, 
    obtener_categoria_tiro, 
    estimar_talla, 
    generar_siguiente_codigo,
    verificar_reservas_expiradas
)

# Configuración inicial de la página
st.set_page_config(
    page_title="Zunii Archive • Denim Studio Pastel",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS Avanzados: Rosa Pastel Aesthetic + Zunii Cherry Identity
st.markdown("""
    <style>
    /* Importación de tipografía limpia */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Fondo General Pastel Soft */
    .stApp {
        background-color: #FFF5F7;
        color: #24384F;
    }
    
    /* Sidebar Estilizada en Rosa Suave */
    [data-testid="stSidebar"] {
        background-color: #FEEBF1;
        border-right: 1px solid #F8C8DC;
    }
    
    /* Headers en Borgoña Cherry */
    h1, h2, h3, h4 {
        color: #6B1724 !important;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    /* Tarjetas de Métricas (KPI Cards) */
    .kpi-card {
        background-color: #FFFFFF;
        border-radius: 16px;
        padding: 20px;
        border: 1px solid #FAD6E3;
        box-shadow: 0 4px 12px rgba(107, 23, 36, 0.04);
        margin-bottom: 15px;
    }
    .kpi-title {
        font-size: 0.85rem;
        color: #8D939A;
        font-weight: 600;
        text-transform: uppercase;
    }
    .kpi-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #6B1724;
        margin-top: 5px;
    }
    .kpi-subtitle {
        font-size: 0.8rem;
        color: #F4A6C1;
        font-weight: 600;
    }

    /* Botones primarios en Borgoña con Hover Rosa */
    .stButton>button {
        background-color: #6B1724;
        color: #FFFFFF;
        font-weight: 600;
        border-radius: 10px;
        border: none;
        padding: 10px 20px;
        transition: all 0.2s ease;
        box-shadow: 0 2px 6px rgba(107, 23, 36, 0.15);
    }
    .stButton>button:hover {
        background-color: #F4A6C1;
        color: #4A0E17;
    }

    /* Pestañas / Tabs Pastel */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 2px solid #F8C8DC;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #FEEBF1;
        border-radius: 10px 10px 0px 0px;
        color: #6B1724;
        font-weight: 600;
        padding: 12px 24px;
        border: 1px solid #F8C8DC;
        border-bottom: none;
    }
    .stTabs [aria-selected="true"] {
        background-color: #6B1724 !important;
        color: #FFFFFF !important;
    }

    /* Cajas de Formulario e Inputs */
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        background-color: #FFFFFF !important;
        border: 1.5px solid #F8C8DC !important;
        border-radius: 10px !important;
        color: #24384F !important;
    }
    
    /* Card de Ayuda Sidebar */
    .sidebar-box {
        background: linear-gradient(135deg, #F8C8DC 0%, #F4A6C1 100%);
        padding: 16px;
        border-radius: 14px;
        color: #4A0E17;
        margin-top: 20px;
    }
    </style>
""", unsafe_allow_html=True)

# Inicializar Base de Datos y Limpieza
init_db()
liberados = verificar_reservas_expiradas()
if liberados > 0:
    st.toast(f"⏳ Se liberaron {liberados} prenda(s) expiradas del inventario.", icon="🌸")

# ---------------------------------------------------------
# SIDEBAR REPLICANDO DISEÑO DEL MANUAL & PDF
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: #6B1724;'>✦ ZUNII ✦</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 0.8rem; color: #8D939A; margin-top: -15px;'>VINTAGE DENIM ARCHIVE</p>", unsafe_allow_html=True)
    st.divider()
    
    st.markdown("### 📌 GESTIÓN CENTRAL")
    opcion_menu = st.radio(
        "Ir a sección:",
        ["📋 Inventario de Jeans", "➕ Registrar Jeans", "📊 Administración de Ventas"],
        label_visibility="collapsed"
    )
    
    st.divider()
    st.markdown("""
        <div class="sidebar-box">
            <h5 style="margin:0; color: #6B1724;">🌸 Todo Bajo Control</h5>
            <p style="font-size:0.8rem; margin-top:6px; margin-bottom:10px;">Organiza tus piezas únicas de archivo y agiliza las reservas de Instagram.</p>
            <small style="color: #6B1724; font-weight: bold;">Zunii System v1.0</small>
        </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# OPCIÓN 1: INVENTARIO DE JEANS (PÁGINA 1 DEL PDF)
# ---------------------------------------------------------
if opcion_menu == "📋 Inventario de Jeans":
    st.title("TU COLECCIÓN, EN ORDEN 🌸")
    st.caption("Inventario de jeans • Cada modelo, tiro, talla y medida. Todo en un solo lugar.")
    
    # Cargar Datos de la BD
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM jeans ORDER BY id DESC", conn)
    conn.close()
    
    total_items = len(df)
    stock_bajo = len(df[df['precio'] < 30000]) if not df.empty else 0 # Ejemplo métrica
    valor_total = df['precio'].sum() if not df.empty else 0
    
    # 3 KPI Cards como el PDF
    col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
    with col_kpi1:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">Jeans en Stock</div>
                <div class="kpi-value">{total_items} uds.</div>
                <div class="kpi-subtitle">Prendas disponibles</div>
            </div>
        """, unsafe_allow_html=True)
        
    with col_kpi2:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">Valor del Inventario</div>
                <div class="kpi-value">${valor_total:,.0f} CLP</div>
                <div class="kpi-subtitle">Valor a precio venta</div>
            </div>
        """, unsafe_allow_html=True)
        
    with col_kpi3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-title">Modelos en Catálogo</div>
                <div class="kpi-value">{len(df['tipo_corte'].unique()) if not df.empty else 0} Cortes</div>
                <div class="kpi-subtitle">Calces clasificados</div>
            </div>
        """, unsafe_allow_html=True)
        
    st.write("---")
    
    # Barra de Búsqueda y Filtros
    st.subheader("Todos los Jeans")
    c_search, c_f1, c_f2 = st.columns([2, 1, 1])
    with c_search:
        search_query = st.text_input("🔍 Buscar por código, marca o tiro...", placeholder="Ej: B001, Low-Rise...")
    with c_f1:
        filtro_corte = st.selectbox("Corte", ["Todos los cortes"] + list(df['tipo_corte'].unique()) if not df.empty else ["Todos los cortes"])
    with c_f2:
        filtro_estado = st.selectbox("Estado", ["Todos los estados"] + list(df['estado'].unique()) if not df.empty else ["Todos los estados"])
        
    # Filtrado de DataFrame
    if not df.empty:
        df_filtered = df.copy()
        if search_query:
            df_filtered = df_filtered[
                df_filtered['codigo'].str.contains(search_query, case=False, na=False) |
                df_filtered['marca_origen'].str.contains(search_query, case=False, na=False) |
                df_filtered['categoria_tiro'].str.contains(search_query, case=False, na=False)
            ]
        if filtro_corte != "Todos los cortes":
            df_filtered = df_filtered[df_filtered['tipo_corte'] == filtro_corte]
        if filtro_estado != "Todos los estados":
            df_filtered = df_filtered[df_filtered['estado'] == filtro_estado]
            
        # Tabla Formateada
        st.dataframe(
            df_filtered[['codigo', 'tipo_corte', 'marca_origen', 'cintura_plano_cm', 'tiro_cm', 'categoria_tiro', 'talla_sugerida', 'precio', 'estado']],
            use_container_width=True,
            hide_index=True,
            column_config={
                "codigo": "SKU / Código",
                "tipo_corte": "Corte",
                "marca_origen": "Marca",
                "cintura_plano_cm": "Cintura (cm)",
                "tiro_cm": "Tiro (cm)",
                "categoria_tiro": "Escala Tiro",
                "talla_sugerida": "Talla Est.",
                "precio": st.column_config.NumberColumn("Precio", format="$%d CLP"),
                "estado": "Estado"
            }
        )
    else:
        st.info("No hay prendas en el inventario. Agrega la primera desde 'Registrar Jeans'.")

# ---------------------------------------------------------
# OPCIÓN 2: REGISTRAR JEANS (PÁGINA 2 DEL PDF)
# ---------------------------------------------------------
elif opcion_menu == "➕ Registrar Jeans":
    st.title("REGISTRAR JEANS 🌸")
    st.caption("Añade un nuevo modelo de archivo y registra cada detalle técnico en plano.")
    
    col_form, col_preview = st.columns([2, 1])
    
    with col_form:
        with st.form("form_nuevo_jean_pdf"):
            st.markdown("#### `01` Información del Modelo")
            c1, c2 = st.columns(2)
            with c1:
                corte = st.selectbox("Corte del Jean *", ["Bootcut", "Flare", "Skinny", "Slim", "Straight", "Short", "Falda"])
                marca = st.text_input("Marca de Origen *", value="Vintage Archive")
            with c2:
                precio = st.number_input("Precio de Venta ($ CLP) *", min_value=1000, value=28000, step=1000)
                condicion = st.text_input("Condición Prenda", value="10/10")
                
            st.markdown("#### `02` Características & Medición Física Zunii (en plano)")
            m1, m2 = st.columns(2)
            with m1:
                cintura = st.number_input("Pretina / Cintura en plano (cm) *", min_value=10.0, max_value=80.0, value=38.0, step=0.5)
                tiro = st.number_input("Tiro Delantero (cm) *", min_value=10.0, max_value=40.0, value=19.0, step=0.5)
            with m2:
                cadera = st.number_input("Cadera en plano (cm) *", min_value=10.0, max_value=80.0, value=48.0, step=0.5)
                largo = st.number_input("Inseam / Largo entrepierna (cm) *", min_value=10.0, max_value=120.0, value=100.0, step=0.5)
            basta = st.number_input("Ancho de Basta (cm)", min_value=5.0, max_value=50.0, value=22.0, step=0.5)
            
            btn_guardar = st.form_submit_button("✔ Guardar Jean en Inventario")
            
            if btn_guardar:
                nuevo_cod = registrar_jean(corte, marca, cintura, tiro, cadera, largo, basta, precio, condicion)
                st.success(f"💖 Modelo `{nuevo_cod}` guardado exitosamente.")
                st.rerun()

    # Previsualización dinámica estilo tarjeta lateral
    with col_preview:
        st.markdown("""
            <div style="background-color: #FFFFFF; padding: 20px; border-radius: 16px; border: 2px solid #F8C8DC;">
                <h4 style="color:#6B1724; margin-top:0;">Tu Nuevo Modelo</h4>
        """, unsafe_allow_html=True)
        
        cod_pred = generar_siguiente_codigo(corte)
        cat_tiro_pred = obtener_categoria_tiro(tiro)
        talla_pred = estimar_talla(cintura)
        
        st.markdown(f"**Código autogenerado:** `{cod_pred}`")
        st.markdown(f"**Corte:** {corte}")
        st.markdown(f"**Tiro:** {cat_tiro_pred} ({tiro} cm)")
        st.markdown(f"**Talla Sugerida:** {talla_pred}")
        st.markdown(f"**Contorno Cintura:** {cintura * 2} cm")
        st.markdown(f"**Precio:** ${precio:,.0f} CLP")
        st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------
# OPCIÓN 3: ADMINISTRACIÓN DE VENTAS (PÁGINA 3 DEL PDF)
# ---------------------------------------------------------
elif opcion_menu == "📊 Administración de Ventas":
    st.title("EL PULSO DE TU NEGOCIO 🌸")
    st.caption("Conoce cuánto vendes, tu ganancia bruta y la proyección de tu tienda Zunii.")
    
    # KPIs Superiores estilo PDF
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown('<div class="kpi-card"><div class="kpi-title">Ventas Totales</div><div class="kpi-value">$1,250,000</div><div class="kpi-subtitle">Ingresos acumulados</div></div>', unsafe_allow_html=True)
    with k2:
        st.markdown('<div class="kpi-card"><div class="kpi-title">Total Invertido</div><div class="kpi-value">$500,000</div><div class="kpi-subtitle">Costo prendas</div></div>', unsafe_allow_html=True)
    with k3:
        st.markdown('<div class="kpi-card"><div class="kpi-title">Ganancia Bruta</div><div class="kpi-value">$750,000</div><div class="kpi-subtitle">Margen 60%</div></div>', unsafe_allow_html=True)
    with k4:
        st.markdown('<div class="kpi-card"><div class="kpi-title">Jeans Vendidos</div><div class="kpi-value">48 uds.</div><div class="kpi-subtitle">Unidades entregadas</div></div>', unsafe_allow_html=True)
        
    st.write("---")
    
    # Gráficos en Tonos Rosa Pastel & Borgoña (Plotly)
    st.subheader("Ventas e Inversión (Mes a Mes)")
    
    # Datos de ejemplo basados en el gráfico del PDF
    data_ventas = pd.DataFrame({
        'Mes': ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun'],
        'Ventas': [180000, 210000, 240000, 220000, 280000, 320000],
        'Inversión': [80000, 90000, 100000, 95000, 110000, 125000]
    })
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=data_ventas['Mes'], y=data_ventas['Ventas'], name='Ventas ($)', marker_color='#6B1724'))
    fig.add_trace(go.Bar(x=data_ventas['Mes'], y=data_ventas['Inversión'], name='Inversión ($)', marker_color='#F8C8DC'))
    
    fig.update_layout(
        barmode='group',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        margin=dict(l=20, r=20, t=30, b=20)
    )
    
    st.plotly_chart(fig, use_container_width=True)