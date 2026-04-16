"""
Utilidades para procesamiento de datos
"""
import re
import pandas as pd
from datetime import datetime
from pathlib import Path
from typing import Optional


def solo_digitos(valor: str) -> str:
    """Extrae solo dígitos de un string."""
    return "".join(ch for ch in str(valor) if ch.isdigit())


def normalizar_nic(valor) -> Optional[str]:
    """
    Normaliza un NIC/Suministro a formato consistente (solo dígitos).
    
    Args:
        valor: Valor a normalizar
        
    Returns:
        String con solo dígitos o None si es NaN
    """
    if pd.isna(valor):
        return None
    
    s = str(valor).strip()
    
    # Eliminar sufijo .0 de floats
    if s.endswith(".0"):
        s = s[:-2]
    
    # Solo dígitos
    s = "".join(ch for ch in s if ch.isdigit())
    
    return s if s else None


def pick_col(df: pd.DataFrame, opciones: list[str]) -> Optional[str]:
    """
    Encuentra la primera columna que coincida (case-insensitive).
    
    Args:
        df: DataFrame a buscar
        opciones: Lista de nombres de columnas posibles
        
    Returns:
        Nombre de columna encontrada o None
    """
    cols = list(df.columns)
    up = {c.upper().strip(): c for c in cols}
    
    # Buscar coincidencia exacta
    for c in opciones:
        if c in cols:
            return c
    
    # Buscar coincidencia case-insensitive
    for c in opciones:
        cu = c.upper().strip()
        if cu in up:
            return up[cu]
    
    return None


def limpiar_nan(valor) -> str:
    """
    Convierte valores NaN/None a string vacío.
    
    Args:
        valor: Valor a limpiar
        
    Returns:
        String vacío si es NaN, sino el valor como string
    """
    if pd.isna(valor):
        return ""
    s = str(valor).strip()
    return "" if s.lower() == "nan" else s


def parse_fecha_hoja(nombre_hoja: str) -> Optional[datetime]:
    """
    Intenta parsear una fecha del nombre de una hoja Excel.
    
    Formatos soportados:
    - "Al DD/MM/YYYY" o "Al DD-MM-YY"
    - "Vuelta Mes-YYYY"
    
    Args:
        nombre_hoja: Nombre de la hoja
        
    Returns:
        datetime o None si no se pudo parsear
    """
    hoy = datetime.today()
    y = hoy.year
    
    # Formato: "Al 26/08/2025"
    m1 = re.search(
        r"Al\s+(\d{1,2})[-/](\d{1,2})(?:[-/](\d{2,4}))?",
        nombre_hoja,
        flags=re.I
    )
    if m1:
        d, mo, yr = m1.group(1), m1.group(2), m1.group(3)
        yr = int(yr) if yr else y
        if yr < 100:
            yr = 2000 + yr
        try:
            return datetime(yr, int(mo), int(d))
        except ValueError:
            return None
    
    # Formato: "Vuelta Agosto-2025"
    m2 = re.search(
        r"Vuelta\s+([A-Za-zÁÉÍÓÚÑáéíóúñ]+)[- ](\d{2,4})",
        nombre_hoja,
        flags=re.I
    )
    if m2:
        mes_txt = m2.group(1).lower()
        yr = int(m2.group(2))
        if yr < 100:
            yr = 2000 + yr
        
        meses = {
            "enero": 1, "febrero": 2, "marzo": 3, "abril": 4,
            "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
            "septiembre": 9, "setiembre": 9, "octubre": 10,
            "noviembre": 11, "diciembre": 12
        }
        mo = meses.get(mes_txt)
        if mo:
            try:
                return datetime(yr, mo, 1)
            except ValueError:
                return None
    
    return None


def obtener_info_archivo(path: Path) -> dict:
    """
    Obtiene información de timestamps de un archivo.
    
    Args:
        path: Ruta al archivo
        
    Returns:
        Dict con mtime, ctime y tamaño
    """
    stt = path.stat()
    return {
        "mtime": datetime.fromtimestamp(stt.st_mtime),
        "ctime": datetime.fromtimestamp(stt.st_ctime),
        "size_mb": round(stt.st_size / (1024 * 1024), 2),
    }


def limpiar_columnas_unnamed(df: pd.DataFrame) -> pd.DataFrame:
    """
    Elimina columnas 'Unnamed' de un DataFrame.
    
    Args:
        df: DataFrame a limpiar
        
    Returns:
        DataFrame sin columnas Unnamed
    """
    return df.loc[:, ~df.columns.str.contains("^Unnamed", case=False)]
