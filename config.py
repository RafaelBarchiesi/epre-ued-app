"""
Configuración centralizada de la aplicación UED Mendoza
"""
from pathlib import Path
import os
from typing import Final

# ============================================================================
# CONFIGURACIÓN DE RUTAS
# ============================================================================

# Ruta base - usar variable de entorno o fallback a carpeta actual
BASE_DIR: Final[Path] = Path(
    os.getenv("UED_BASE_DIR", Path(__file__).parent.resolve())
).resolve()

# Rutas de archivos de datos
DATA_DIR: Final[Path] = BASE_DIR / "Base de Datos"
UPLOADS_DIR: Final[Path] = BASE_DIR / "uploads"

# Archivos específicos
ARCHIVO_PADRON_NACIONAL: Final[Path] = DATA_DIR / "Padrón Electrodependientes Nacionales - MENDOZA.xlsx"
ARCHIVO_PADRON_PROVINCIAL: Final[Path] = DATA_DIR / "Padron de Electrodependientes Provinciales.xlsx"
ARCHIVO_HISTORIAL: Final[Path] = DATA_DIR / "Historial_Notificaciones.xlsx"
ARCHIVO_INDICADOR: Final[Path] = DATA_DIR / "Indicador UED.xlsx"
ARCHIVO_RECHAZADOS: Final[Path] = DATA_DIR / "Listado de Electrodependiente rechazados.xlsx"
ARCHIVO_PROXIMO_ENVIO: Final[Path] = DATA_DIR / "Proximo Envio.xlsx"
ARCHIVO_BAJAS_NO_RENOVAR: Final[Path] = DATA_DIR / "Bajas por NO Renovar (26-08).xlsx"
ARCHIVO_ENVIOS_MS: Final[Path] = DATA_DIR / "Envíos a MS Provincia.xlsx"

# Logo
LOGO_PATH: Final[Path] = BASE_DIR / "epre_logo.png"

# ============================================================================
# CONFIGURACIÓN DE CACHE
# ============================================================================

CACHE_TTL: Final[int] = None  # 5 minutos

# ============================================================================
# CONFIGURACIÓN DE COLUMNAS
# ============================================================================

# Columnas oficiales del historial de notificaciones
COLS_HISTORIAL: Final[list[str]] = [
    "N° Suministro",
    "Nombre Electrodependiente",
    "Nombre Titular",
    "Contactos",
    "WSP Enviado",
    "Fecha Notificación",
    "Estado Notificación",
    "Observaciones de Notificación por WSP",
    "Tipo Notificación",
    "Otras Observaciones",
    "Visto",
    "Respondió",
    "Última Acción",
    "Estado Caso"
]

# Mapeo de columnas legacy a columnas oficiales
RENAME_LEGACY: Final[dict[str, str]] = {
    "Nº SUMINISTRO": "N° Suministro",
    "NRO SUMINISTRO": "N° Suministro",
    "NRO. SUMINISTRO": "N° Suministro",
    "SUMINISTRO": "N° Suministro",
    "NIC": "N° Suministro",
    "NOMBRE ELECTRODEPENDIENTE": "Nombre Electrodependiente",
    "telefonos_total": "Contactos",
    "telefonos_enviados": "WSP Enviado",
    "Observaciones": "Observaciones de Notificación por WSP",
    "observaciones": "Observaciones de Notificación por WSP",
    "Fecha": "Fecha Notificación",
    "Resultado": "Estado Notificación",
    "Mensaje": "Observaciones de Notificación por WSP",
    "Distribuidora": "Otras Observaciones",
    "Fecha Notificacion": "Fecha Notificación",
    "Estado Notificacion": "Estado Notificación",
    "Tipo Notificacion": "Tipo Notificación",
    "Visto?": "Visto",
    "Respondio": "Respondió",
}

# ============================================================================
# CONFIGURACIÓN DE UI
# ============================================================================

# Divisores HTML
SMALL_DIVIDER: Final[str] = """
<hr style="margin:10px 0 16px 0; border:none; border-top:1px solid #0c4b8e;">
"""

BIG_DIVIDER: Final[str] = """
<hr style="margin:18px 0 22px 0; border:none; border-top:3px solid #0c4b8e;">
"""

# Opciones para el selector de estado de caso
OPCIONES_ESTADO_CASO: Final[list[str]] = [
    "",
    "Sin contacto",
    "En seguimiento",
    "Documentación recibida",
    "Caso cerrado"
]

# ============================================================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ============================================================================

APP_TITLE: Final[str] = "UED de Mendoza"
APP_LAYOUT: Final[str] = "wide"
