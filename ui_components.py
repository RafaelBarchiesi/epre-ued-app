"""
Componentes de UI reutilizables
"""
import streamlit as st
import pandas as pd
from pathlib import Path
from typing import Optional

from config import SMALL_DIVIDER, BIG_DIVIDER, LOGO_PATH, APP_TITLE


def renderizar_header():
    """Renderiza el encabezado de la aplicación con logo y título."""
    col1, col2 = st.columns([0.15, 0.85])
    
    with col1:
        try:
            if LOGO_PATH.exists():
                st.image(str(LOGO_PATH), use_container_width=True)
            else:
                st.markdown(
                    "<h2 style='margin:0'>EPRE Mendoza</h2>",
                    unsafe_allow_html=True
                )
        except Exception:
            st.markdown(
                "<h2 style='margin:0'>EPRE Mendoza</h2>",
                unsafe_allow_html=True
            )
    
    with col2:
        st.markdown(
            "<h1 style='margin-bottom: 0;'>Usuarios Electrodependientes de Mendoza</h1>",
            unsafe_allow_html=True
        )


def date_badge(fecha: str, tipo: str = "past") -> str:
    """
    Genera un badge HTML para una fecha.
    
    Args:
        fecha: Fecha en formato string
        tipo: "past" (azul) o "future" (verde)
        
    Returns:
        HTML del badge
    """
    if tipo == "future":
        bg, fg = "#E8F5E9", "#2E7D32"  # verde
    else:
        bg, fg = "#E3F2FD", "#1565C0"  # azul
    
    return f"""
    <span style="
        background-color:{bg};
        color:{fg};
        padding:4px 10px;
        border-radius:8px;
        font-weight:600;
        display:inline-block;
        font-size:14px;">
        📅 {fecha}
    </span>
    """


def renderizar_metricas_evolucion(df: pd.DataFrame):
    """
    Renderiza métricas de la evolución del padrón.
    
    Args:
        df: DataFrame con datos de evolución
    """
    if df.empty:
        st.warning("📊 No hay datos de evolución disponibles")
        return
    
    last = df.iloc[-1]
    prev = df.iloc[-2] if len(df) >= 2 else None
    
    def calcular_delta(col):
        if prev is None or col not in df.columns:
            return None
        try:
            return float(last[col]) - float(prev[col])
        except:
            return None
    
    # Mapeo de columnas a labels
    mapping = [
        ("TOTAL", "TOTAL"),
        ("DISPOSICIÓN VIGENTE", "DISP. VIGENTE"),
        ("DISPOSICIÓN VENCIDA", "DISP. VENCIDA"),
        ("NO POSEE DISPOSICIÓN", "SIN DISP."),
        ('UED que están "MAL"', 'UED "MAL"'),
        ("DV / TOTAL", "DV / TOTAL"),
    ]
    
    # Filtrar solo columnas existentes
    mapping_valido = [(c, l) for c, l in mapping if c in df.columns]
    
    if not mapping_valido:
        st.warning("⚠️ No se encontraron columnas de métricas esperadas")
        return
    
    cols_metric = st.columns(len(mapping_valido))
    
    for col_ui, (colname, label) in zip(cols_metric, mapping_valido):
        with col_ui:
            val = last[colname]
            delta = calcular_delta(colname)
            
            if colname == "DV / TOTAL":
                val_str = f"{float(val) * 100:.1f}%"
                delta_str = f"{float(delta) * 100:+.1f} pp" if isinstance(delta, (int, float)) else None
                st.metric(label, val_str, delta=delta_str)
            else:
                st.metric(
                    label,
                    f"{val:,.0f}" if isinstance(val, (int, float)) else str(val),
                    delta=f"{delta:+.0f}" if isinstance(delta, (int, float)) else None
                )
    
    # Fecha de última medición
    if "FECHA" in df.columns:
        fecha_str = last["FECHA"].strftime("%d/%m/%Y")
        st.markdown(f"**Última medición:** {fecha_str}")


def renderizar_grafico_evolucion(df: pd.DataFrame):
    """
    Renderiza el gráfico de evolución con selector de series.
    
    Args:
        df: DataFrame con datos de evolución
    """
    if df.empty or "FECHA" not in df.columns:
        return
    
    st.markdown(SMALL_DIVIDER, unsafe_allow_html=True)
    
    # Opciones de series para graficar
    opciones = [
        c for c in df.columns
        if c != "FECHA" and pd.api.types.is_numeric_dtype(df[c])
    ]
    
    # Series por defecto
    default = [
        c for c in ["TOTAL", "DISPOSICIÓN VIGENTE", "DISPOSICIÓN VENCIDA", "NO POSEE DISPOSICIÓN"]
        if c in opciones
    ]
    
    series = st.multiselect(
        "Series a graficar",
        opciones,
        default=default
    )
    
    if series:
        chart_df = df[["FECHA"] + series].set_index("FECHA")
        st.line_chart(chart_df)


def mostrar_mensaje_archivo_faltante(path: Path, nombre_descriptivo: str):
    """
    Muestra un mensaje cuando falta un archivo requerido.
    
    Args:
        path: Ruta del archivo faltante
        nombre_descriptivo: Nombre descriptivo del archivo
    """
    st.warning(f"📁 No se encontró el archivo: **{nombre_descriptivo}**")
    st.info(f"Ruta esperada: `{path}`")


def mostrar_estado_usuario(estado: str, color: str):
    """
    Muestra un badge de estado para un usuario.
    
    Args:
        estado: Texto del estado
        color: Color en formato hex
    """
    st.markdown(
        f"""
        <div style="
            padding:8px 16px;
            border-radius:8px;
            background:{color};
            color:white;
            font-weight:600;
            display:inline-block;
            margin:8px 0;">
            {estado}
        </div>
        """,
        unsafe_allow_html=True
    )


def crear_contenedor_info(titulo: str, icono: str = "ℹ️"):
    """
    Crea un contenedor con título para mostrar información.
    
    Args:
        titulo: Título del contenedor
        icono: Icono emoji (opcional)
        
    Returns:
        Contexto del contenedor
    """
    st.markdown(f'<h3 style="color:black;">{icono} {titulo}</h3>', unsafe_allow_html=True)
    return st.container(border=True)


def mostrar_dataframe_limpio(
    df: pd.DataFrame,
    ocultar_columnas: Optional[list[str]] = None
):
    """
    Muestra un DataFrame limpiando columnas especificadas.
    
    Args:
        df: DataFrame a mostrar
        ocultar_columnas: Lista de columnas a ocultar (opcional)
    """
    if df.empty:
        st.info("ℹ️ No hay datos para mostrar")
        return
    
    df_display = df.copy()
    
    # Eliminar columnas unnamed
    df_display = df_display.loc[:, ~df_display.columns.str.contains("Unnamed", case=False)]
    
    # Ocultar columnas específicas
    if ocultar_columnas:
        df_display = df_display.drop(columns=ocultar_columnas, errors="ignore")
    
    st.dataframe(df_display, use_container_width=True, hide_index=True)


def separador_pequeno():
    """Renderiza un separador pequeño."""
    st.markdown(SMALL_DIVIDER, unsafe_allow_html=True)


def separador_grande():
    """Renderiza un separador grande."""
    st.markdown(BIG_DIVIDER, unsafe_allow_html=True)
