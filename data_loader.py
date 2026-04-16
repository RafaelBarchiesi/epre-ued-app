"""
Módulo de carga de datos con caché optimizado
"""
import pandas as pd
import streamlit as st
from pathlib import Path
from typing import Optional

from config import CACHE_TTL, COLS_HISTORIAL, RENAME_LEGACY
from utils import (
    solo_digitos, pick_col, limpiar_nan, parse_fecha_hoja,
    limpiar_columnas_unnamed
)


@st.cache_data(ttl=CACHE_TTL, show_spinner="📊 Cargando padrón nacional...")
def cargar_padron_nacional(path: Path) -> dict[str, pd.DataFrame]:
    """
    Carga todas las hojas del Padrón Nacional.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        Dict con nombre_hoja: DataFrame
    """
    if not path.exists():
        st.warning(f"📁 No se encontró: {path}")
        return {}
    
    try:
        xls = pd.ExcelFile(path)
        datos = {}
        
        for hoja in xls.sheet_names:
            try:
                # Caso especial para hoja de bajas
                if hoja.upper() == "BAJAS POR NO RENOVAR":
                    df = pd.read_excel(xls, sheet_name=hoja, header=1)
                else:
                    df = pd.read_excel(xls, sheet_name=hoja)
                
                datos[hoja] = df
            except Exception as e:
                st.warning(f"⚠️ No se pudo leer la hoja '{hoja}': {e}")
        
        return datos
    
    except Exception as e:
        st.error(f"❌ Error al cargar padrón nacional: {e}")
        return {}


@st.cache_data(ttl=CACHE_TTL, show_spinner="🍇 Cargando padrón provincial...")
def cargar_padron_provincial(path: Path) -> pd.DataFrame:
    """
    Carga y consolida el Padrón Provincial.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame consolidado con columna _NIC_ normalizada
    """
    if not path.exists():
        st.warning(f"📁 No se encontró: {path}")
        return pd.DataFrame()
    
    try:
        xls = pd.ExcelFile(path)
        frames = []
        
        for hoja in xls.sheet_names:
            df = pd.read_excel(xls, sheet_name=hoja, header=0)
            
            # Limpiar columnas sin nombre
            df = limpiar_columnas_unnamed(df)
            df.columns = df.columns.str.strip()
            
            # Determinar estado según nombre de hoja
            estado = "Baja" if "baja" in hoja.lower() else "Activo"
            df["Estado"] = estado
            df["Hoja"] = hoja
            
            # Detectar y normalizar columna de suministro
            c_nic = pick_col(df, [
                "SUMINISTRO", "SUMI", "Nº SUMINISTRO", "NRO SUMINISTRO",
                "NIC", "N° SUMINISTRO", "NRO. SUMINISTRO"
            ])
            
            if c_nic:
                df["_NIC_"] = df[c_nic].astype(str).map(solo_digitos)
            else:
                df["_NIC_"] = ""
            
            frames.append(df)
        
        if not frames:
            return pd.DataFrame()
        
        # Consolidar y asegurar tipo string para NIC
        resultado = pd.concat(frames, ignore_index=True)
        resultado["_NIC_"] = resultado["_NIC_"].astype(str)
        
        return resultado
    
    except Exception as e:
        st.error(f"❌ Error al cargar padrón provincial: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=CACHE_TTL, show_spinner="📱 Cargando historial...")
def cargar_historial(path: Path) -> pd.DataFrame:
    """
    Carga el historial de notificaciones en formato oficial.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame con columnas oficiales normalizadas
    """
    if not path.exists():
        return pd.DataFrame(columns=COLS_HISTORIAL)
    
    try:
        xls = pd.ExcelFile(path)
        hojas = xls.sheet_names
        
        # Buscar hojas de historial
        hojas_hist = [h for h in hojas if h.lower().startswith("hist_")]
        
        if hojas_hist:
            # Consolidar múltiples hojas
            df = pd.concat(
                (pd.read_excel(path, sheet_name=h) for h in hojas_hist),
                ignore_index=True
            )
        else:
            # Hoja única
            hoja = "historial" if "historial" in hojas else hojas[0]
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
        
        # Reordenar columnas
        df = df[COLS_HISTORIAL].copy()
        
        # Limpiar valores NaN
        for c in COLS_HISTORIAL:
            if c != "Fecha Notificación":
                df[c] = df[c].map(limpiar_nan)
        
        # Parsear fecha
        df["Fecha Notificación"] = pd.to_datetime(
            df["Fecha Notificación"],
            errors="coerce"
        )
        
        # Ordenar por fecha descendente
        return df.sort_values(
            "Fecha Notificación",
            ascending=False,
            na_position="last"
        ).reset_index(drop=True)
    
    except Exception as e:
        st.error(f"❌ Error al cargar historial: {e}")
        return pd.DataFrame(columns=COLS_HISTORIAL)


@st.cache_data(ttl=CACHE_TTL)
def cargar_indicador(path: Path) -> pd.DataFrame:
    """
    Carga el archivo de indicadores/evolución del padrón.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame con columna FECHA parseada
    """
    if not path.exists():
        return pd.DataFrame()
    
    try:
        xls = pd.ExcelFile(path)
        
        # Buscar hoja con "evoluc" en el nombre
        hoja = next(
            (h for h in xls.sheet_names if "evoluc" in h.lower()),
            xls.sheet_names[0]
        )
        
        df = pd.read_excel(path, sheet_name=hoja)
        
        # Normalizar columna de fecha
        if "FECHA" in df.columns:
            df["FECHA"] = pd.to_datetime(df["FECHA"], errors="coerce")
            df = df.dropna(subset=["FECHA"]).sort_values("FECHA")
        
        # Asegurar tipos numéricos donde sea posible
        for c in df.columns:
            if c != "FECHA":
                df[c] = pd.to_numeric(df[c], errors="ignore")
        
        return df.reset_index(drop=True)
    
    except Exception as e:
        st.error(f"❌ Error al cargar indicadores: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=CACHE_TTL)
def cargar_rechazados(path: Path) -> Optional[pd.DataFrame]:
    """
    Carga el listado de electrodependientes rechazados.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame o None si hay error
    """
    if not path.exists():
        return None
    
    try:
        return pd.read_excel(path)
    except Exception:
        return None


@st.cache_data(ttl=CACHE_TTL)
def cargar_proximo_envio(path: Path) -> Optional[pd.DataFrame]:
    """
    Carga el archivo de próximo envío al Ministerio de Salud.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame o None si hay error
    """
    if not path.exists():
        return None
    
    try:
        xls = pd.ExcelFile(path)
        hoja_envio = next(
            (s for s in xls.sheet_names if "env" in s.lower()),
            xls.sheet_names[0]
        )
        return pd.read_excel(xls, sheet_name=hoja_envio)
    except Exception:
        return None


@st.cache_data(ttl=CACHE_TTL)
def cargar_bajas_no_renovar(path: Path) -> pd.DataFrame:
    """
    Carga el archivo de bajas por NO renovar.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame con columnas _NIC_, _DNI_ y _FECHA_BAJA_ normalizadas
    """
    if not path.exists():
        return pd.DataFrame()
    
    try:
        # Intentar cargar con nombre de hoja específico
        try:
            df = pd.read_excel(path, sheet_name="Hoja1")
        except:
            xls = pd.ExcelFile(path)
            df = pd.read_excel(xls, sheet_name=xls.sheet_names[0])
        
        # Detectar columna NIC
        c_nic = pick_col(df, [
            "Nº SUMINISTRO", "N° SUMINISTRO", "NRO SUMINISTRO",
            "NRO. SUMINISTRO", "SUMINISTRO", "NIC"
        ])
        
        # Detectar columna DNI
        c_dni = pick_col(df, [
            "DNI", "D.N.I.", "NRO DNI", "N° DNI", "DNI ELECTRODEPENDIENTE"
        ])
        
        # Normalizar columnas auxiliares
        if c_nic:
            df["_NIC_"] = df[c_nic].astype(str).map(solo_digitos)
        else:
            df["_NIC_"] = ""
        
        if c_dni:
            df["_DNI_"] = df[c_dni].astype(str).map(solo_digitos)
        else:
            df["_DNI_"] = ""
        
        # Limpiar columnas unnamed
        df = limpiar_columnas_unnamed(df)
        
        # Detectar columna de fecha de baja
        c_fecha_baja = pick_col(df, [
            "Fecha que se da de BAJA",
            "Fecha de Baja",
            "Fecha Baja",
            "FECHA BAJA"
        ])
        
        # Parsear fecha con formato argentino (día primero)
        if c_fecha_baja:
            df["_FECHA_BAJA_RAW_"] = df[c_fecha_baja]
            df["_FECHA_BAJA_"] = pd.to_datetime(
                df[c_fecha_baja],
                errors="coerce",
                dayfirst=True
            )
        else:
            df["_FECHA_BAJA_"] = pd.NaT
        
        return df
    
    except Exception as e:
        st.error(f"❌ Error al cargar bajas por NO renovar: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=CACHE_TTL)
def cargar_envios_ms(path: Path) -> pd.DataFrame:
    """
    Carga el archivo de envíos al Ministerio de Salud Provincial.
    
    Args:
        path: Ruta al archivo Excel
        
    Returns:
        DataFrame consolidado con fechas parseadas
    """
    if not path.exists():
        return pd.DataFrame(columns=[
            "Suministro", "Nombre", "DNI", "Distribuidora", "Tipo", "Fecha"
        ])
    
    try:
        xls = pd.ExcelFile(path)
        frames = []
        
        for hoja in xls.sheet_names:
            df = pd.read_excel(xls, sheet_name=hoja)
            
            # Detectar columnas relevantes
            c_nic = pick_col(df, [
                "SUMINISTRO", "Nº SUMINISTRO", "NRO SUMINISTRO",
                "NIC", "N° SUMINISTRO", "NRO. SUMINISTRO"
            ])
            c_nom = pick_col(df, ["NOMBRE", "APELLIDO Y NOMBRE"])
            c_dni = pick_col(df, ["DNI", "NRO DOCUMENTO", "DOCUMENTO"])
            c_dis = pick_col(df, ["DISTRIBUIDORA", "Distribuidora"])
            
            # Normalizar datos
            df["_NIC_"] = df[c_nic].astype(str).map(solo_digitos) if c_nic else ""
            df["_NOMBRE_"] = df[c_nom] if c_nom else ""
            df["_DNI_"] = df[c_dni].astype(str).map(solo_digitos) if c_dni else ""
            df["_DISTRIB_"] = df[c_dis] if c_dis else None
            
            # Determinar tipo de operación
            tipo = "Vuelta" if "vuelta" in hoja.lower() else "Envío"
            fecha_hoja = parse_fecha_hoja(hoja)
            
            # Crear DataFrame consolidado
            out = pd.DataFrame({
                "Suministro": df["_NIC_"].fillna(""),
                "Nombre": df["_NOMBRE_"].fillna(""),
                "DNI": df["_DNI_"].fillna(""),
                "Distribuidora": df["_DISTRIB_"],
                "Tipo": f"{tipo} {hoja}",
                "Fecha": fecha_hoja
            })
            
            # Filtrar filas sin suministro
            out = out[out["Suministro"].astype(str).str.len() > 0]
            frames.append(out)
        
        if not frames:
            return pd.DataFrame(columns=[
                "Suministro", "Nombre", "DNI", "Distribuidora", "Tipo", "Fecha"
            ])
        
        df_total = pd.concat(frames, ignore_index=True)
        df_total["Fecha"] = pd.to_datetime(df_total["Fecha"], errors="coerce")
        
        return df_total
    
    except Exception as e:
        st.error(f"❌ Error al cargar envíos MS: {e}")
        return pd.DataFrame(columns=[
            "Suministro", "Nombre", "DNI", "Distribuidora", "Tipo", "Fecha"
        ])
