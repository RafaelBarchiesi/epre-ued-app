"""
Pestaña de SEGUIMIENTO - Edición del historial de notificaciones
"""
import streamlit as st
import pandas as pd
from pathlib import Path

from config import (
    BASE_DIR, ARCHIVO_HISTORIAL, COLS_HISTORIAL,
    RENAME_LEGACY, OPCIONES_ESTADO_CASO, BIG_DIVIDER, SMALL_DIVIDER
)
from ui_components import separador_grande


def renderizar_tab_seguimiento():
    """Renderiza la pestaña de seguimiento de notificaciones."""
    
    if not ARCHIVO_HISTORIAL.exists():
        st.warning(f"📁 No se encontró el historial en: {ARCHIVO_HISTORIAL}")
        st.info(
            "Pegá el archivo 'Historial_Notificaciones.xlsx' dentro de "
            "la carpeta 'Base de Datos'."
        )
        return
    
    st.markdown(BIG_DIVIDER, unsafe_allow_html=True)
    st.markdown(
        '### 📱 Consultá las notificaciones que se le han realizado a un '
        'usuario electrodependiente'
    )
    
    # Cargar datos con esquema oficial
    df = _cargar_historial_con_esquema_oficial(ARCHIVO_HISTORIAL)
    
    if df.empty:
        st.warning("No hay datos en el historial.")
        return
    
    # Filtros
    col1, col2, col3 = st.columns([1, 1, 1.2])
    
    with col1:
        tipos = [""] + sorted([
            t for t in df["Tipo Notificación"].dropna().unique().tolist() if t
        ])
        filtro_tipo = st.selectbox("Filtrar por Tipo de Notificación", tipos, index=0)
    
    with col2:
        fechas_unicas = df["Fecha Notificación"].dropna().dt.date.unique()
        fechas = [""] + [d.strftime("%d/%m/%Y") for d in sorted(fechas_unicas)]
        filtro_fecha = st.selectbox("Filtrar por Fecha", fechas, index=0)
    
    with col3:
        q_sumi = st.text_input("Buscar por N° de Suministro").strip()
    
    # Aplicar filtros
    df_filtrado = df.copy()
    
    if filtro_tipo:
        df_filtrado = df_filtrado[df_filtrado["Tipo Notificación"] == filtro_tipo]
    
    if filtro_fecha:
        f_sel = pd.to_datetime(filtro_fecha, dayfirst=True)
        df_filtrado = df_filtrado[df_filtrado["Fecha Notificación"].dt.date == f_sel.date()]
    
    if q_sumi:
        df_filtrado = df_filtrado[
            df_filtrado["N° Suministro"].astype(str).str.contains(q_sumi, case=False, na=False)
        ]
    
    st.caption(f"{len(df_filtrado)} filas (de {len(df)})")
    
    # Editor de datos
    vista = df_filtrado.reset_index().rename(columns={"index": "__rowid__"})
    
    columnas_vista = [
        "__rowid__",
        "Fecha Notificación",
        "Tipo Notificación",
        "Estado Notificación",
        "N° Suministro",
        "Nombre Electrodependiente",
        "Nombre Titular",
        "Contactos",
        "WSP Enviado",
        "Visto",
        "Respondió",
        "Estado Caso",
        "Última Acción",
        "Otras Observaciones",
        "Observaciones de Notificación por WSP",
    ]
    
    # Asegurar que todas las columnas existen
    for c in columnas_vista:
        if c not in vista.columns:
            vista[c] = ""
    
    # Configuración de columnas para el editor
    cfg = {
        "__rowid__": st.column_config.Column("id", disabled=True),
        "Fecha Notificación": st.column_config.Column("Fecha Notificación", disabled=True),
        "Tipo Notificación": st.column_config.Column("Tipo Notificación", disabled=True),
        "Estado Notificación": st.column_config.Column("Estado Notificación", disabled=True),
        "N° Suministro": st.column_config.Column("N° Suministro", disabled=True),
        "Nombre Electrodependiente": st.column_config.Column("Nombre Electrodependiente", disabled=True),
        "Nombre Titular": st.column_config.Column("Nombre Titular", disabled=True),
        "Contactos": st.column_config.Column("Contactos", disabled=True),
        "WSP Enviado": st.column_config.Column("WSP Enviado", disabled=True),
        "Visto": st.column_config.CheckboxColumn("Visto", default=False),
        "Respondió": st.column_config.CheckboxColumn("Respondió", default=False),
        "Estado Caso": st.column_config.SelectboxColumn(
            "Estado Caso",
            options=OPCIONES_ESTADO_CASO,
            default=""
        ),
        "Última Acción": getattr(st.column_config, "TextColumn", st.column_config.Column)("Última Acción"),
        "Otras Observaciones": getattr(st.column_config, "TextColumn", st.column_config.Column)("Otras Observaciones"),
        "Observaciones de Notificación por WSP": st.column_config.Column(
            "Observaciones de Notificación por WSP", 
            disabled=True
        ),
    }
    
    # Editor interactivo
    edited = st.data_editor(
        vista[[c for c in columnas_vista if c in vista.columns]],
        num_rows="fixed",
        column_config=cfg,
        hide_index=True,
        use_container_width=True,
        key="editor_seguimiento",
    )
    
    # Botón para guardar cambios
    if st.button("💾 Guardar cambios en historial"):
        _guardar_cambios(df, edited, columnas_vista, ARCHIVO_HISTORIAL)


def _cargar_historial_con_esquema_oficial(path: Path) -> pd.DataFrame:
    """
    Carga el historial aplicando esquema oficial y mapeo de columnas legacy.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame con esquema oficial
    """
    try:
        # Leer Excel
        xls = pd.ExcelFile(path)
        hojas_hist = [h for h in xls.sheet_names if h.lower().startswith("hist_")]
        hoja = hojas_hist[0] if hojas_hist else (
            "historial" if "historial" in xls.sheet_names else xls.sheet_names[0]
        )
        
        df = pd.read_excel(path, sheet_name=hoja)
        
        # Normalizar nombres de columnas
        df.columns = [str(c).strip() for c in df.columns]
        
        # Aplicar mapeo legacy
        renamer = {c: RENAME_LEGACY[c] for c in df.columns if c in RENAME_LEGACY}
        if renamer:
            df = df.rename(columns=renamer)
        
        # Asegurar todas las columnas oficiales
        for c in COLS_HISTORIAL:
            if c not in df.columns:
                df[c] = ""
        
        # Reordenar y tipar
        df = df[COLS_HISTORIAL].copy()
        df["Fecha Notificación"] = pd.to_datetime(df["Fecha Notificación"], errors="coerce")
        
        for c in ["Visto", "Respondió"]:
            df[c] = df[c].fillna(False).astype(bool)
        
        for c in [col for col in COLS_HISTORIAL if col not in ["Fecha Notificación", "Visto", "Respondió"]]:
            df[c] = df[c].fillna("").astype(str)
        
        return df
    
    except Exception as e:
        st.error(f"❌ Error al cargar historial: {e}")
        return pd.DataFrame(columns=COLS_HISTORIAL)


def _guardar_cambios(
    df_original: pd.DataFrame,
    edited: pd.DataFrame,
    columnas_vista: list[str],
    path: Path
):
    """
    Guarda los cambios del editor en el archivo Excel.
    
    Args:
        df_original: DataFrame original
        edited: DataFrame editado
        columnas_vista: Lista de columnas visibles
        path: Ruta al archivo Excel
    """
    try:
        # Preparar DataFrame completo con índices
        df_full = df_original.copy().reset_index().rename(columns={"index": "__rowid__"})
        
        # Asegurar columnas
        for c in columnas_vista:
            if c not in df_full.columns:
                df_full[c] = ""
            if c not in edited.columns:
                edited[c] = ""
        
        # Aplicar cambios fila por fila
        for _, row in edited.iterrows():
            rid = row["__rowid__"]
            for col in columnas_vista:
                if col in df_full.columns:
                    df_full.loc[df_full["__rowid__"] == rid, col] = row[col]
        
        # Limpiar y preparar para guardar
        df_out = df_full.drop(columns=["__rowid__"], errors="ignore")
        df_out["Fecha Notificación"] = pd.to_datetime(df_out["Fecha Notificación"], errors="coerce")
        
        for c in ["Visto", "Respondió"]:
            df_out[c] = df_out[c].fillna(False).astype(bool)
        
        df_out = df_out[COLS_HISTORIAL]
        
        # Guardar en Excel
        with pd.ExcelWriter(path, engine="openpyxl", mode="w") as writer:
            df_out.to_excel(writer, index=False, sheet_name="historial")
        
        # Limpiar caché
        st.cache_data.clear()
        
        st.success("✅ Cambios guardados en el historial.")
        st.balloons()
    
    except PermissionError:
        st.error(
            "🔒 No pude escribir el Excel. ¿Está abierto? "
            "Cerralo y probá de nuevo."
        )
    except Exception as e:
        st.error(f"❌ Error al guardar: {type(e).__name__}: {e}")
        st.exception(e)
