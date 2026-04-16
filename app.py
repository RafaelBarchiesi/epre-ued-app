"""
Aplicación de Consultas - Usuarios Electrodependientes de Mendoza (OPTIMIZADA)

Versión completa con todas las funcionalidades implementadas.

Mejoras principales:
- Código modular y organizado
- Configuración centralizada
- Mejor manejo de errores
- Caché optimizado
- Sin código duplicado
- Documentación clara
- Todas las pestañas funcionales
"""
import streamlit as st

# Importar configuración
from config import APP_TITLE, APP_LAYOUT, BASE_DIR

# Importar componentes UI
from ui_components import renderizar_header

# Importar pestañas
from tab_informacion import renderizar_tab_informacion
from tab_consulta import renderizar_tab_consulta
from tab_seguimiento import renderizar_tab_seguimiento

# ============================================================================
# CONFIGURACIÓN DE PÁGINA (debe ser lo primero)
# ============================================================================
st.set_page_config(page_title=APP_TITLE, layout=APP_LAYOUT)

# ============================================================================
# ENCABEZADO
# ============================================================================
renderizar_header()

# ============================================================================
# TABS PRINCIPALES
# ============================================================================
tab_info, tab_consulta, tab_seguimiento = st.tabs([
    "ℹ️ INFORMACIÓN",
    "🔎 CONSULTA",
    "🛠️ SEGUIMIENTO"
])

# ============================================================================
# PESTAÑA: INFORMACIÓN
# ============================================================================
with tab_info:
    try:
        renderizar_tab_informacion()
    except Exception as e:
        st.error("🔴 Error al renderizar la pestaña INFORMACIÓN:")
        st.exception(e)

# ============================================================================
# PESTAÑA: CONSULTA
# ============================================================================
with tab_consulta:
    try:
        renderizar_tab_consulta()
    except Exception as e:
        st.error("🔴 Error al renderizar la pestaña CONSULTA:")
        st.exception(e)

# ============================================================================
# PESTAÑA: SEGUIMIENTO
# ============================================================================
with tab_seguimiento:
    try:
        renderizar_tab_seguimiento()
    except Exception as e:
        st.error("🔴 Error al renderizar la pestaña SEGUIMIENTO:")
        st.exception(e)

# ============================================================================
# FOOTER
# ============================================================================
st.markdown("---")
st.caption(f"📍 Ruta de datos: `{BASE_DIR}`")
st.caption("🚀 Versión 2.0 - Optimizada y completa")
