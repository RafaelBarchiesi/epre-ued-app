"""
Pestaña de CONSULTA - Búsqueda de usuarios electrodependientes
"""
import streamlit as st
import pandas as pd
from pathlib import Path

from config import (
    BASE_DIR, ARCHIVO_PADRON_NACIONAL, ARCHIVO_PADRON_PROVINCIAL,
    ARCHIVO_RECHAZADOS, ARCHIVO_PROXIMO_ENVIO, ARCHIVO_HISTORIAL,
    ARCHIVO_BAJAS_NO_RENOVAR, COLS_HISTORIAL
)
from data_loader import (
    cargar_padron_nacional, cargar_padron_provincial, cargar_rechazados,
    cargar_proximo_envio, cargar_historial, cargar_bajas_no_renovar
)
from ui_components import (
    separador_grande, separador_pequeno, crear_contenedor_info,
    mostrar_dataframe_limpio
)
from utils import solo_digitos, obtener_info_archivo, limpiar_nan, pick_col


def renderizar_tab_consulta():
    """Renderiza la pestaña de consulta de usuarios."""
    
    separador_grande()
    st.markdown(
        '### 🔎 Consultá si un usuario está activo o ha sido dado de baja '
        'del padrón NACIONAL y/o PROVINCIAL',
        unsafe_allow_html=True
    )
    
    # Verificar archivos necesarios
    archivos_requeridos = [
        ARCHIVO_PADRON_NACIONAL,
        ARCHIVO_PADRON_PROVINCIAL,
        ARCHIVO_RECHAZADOS,
        ARCHIVO_PROXIMO_ENVIO,
        ARCHIVO_HISTORIAL,
        ARCHIVO_BAJAS_NO_RENOVAR,
    ]
    
    faltan = [p.name for p in archivos_requeridos if not p.exists()]
    
    if faltan:
        st.error(
            "❌ Faltan estos archivos en Base de Datos:\n- " + 
            "\n- ".join(faltan)
        )
        st.info(
            "💡 Colocá todos los archivos Excel en la carpeta 'Base de Datos' "
            "junto a la aplicación."
        )
        return
    
    # Mostrar fecha de actualización
    _mostrar_fecha_actualizacion(ARCHIVO_PADRON_NACIONAL)
    
    # CSS personalizado para búsqueda
    _aplicar_estilos_busqueda()
    
    # Buscador
    col1, col2 = st.columns([3, 1])
    
    with col1:
        nic = st.text_input(
            "🔍 Ingresá N° de suministro (sin los ceros del principio)",
            ""
        ).strip()
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🔄 Buscar"):
            st.cache_data.clear()
    
    # Si no hay NIC, no buscar
    if not nic:
        st.info("👆 Ingresá un número de suministro para buscar")
        return
    
    # Normalizar NIC
    nic_obj = solo_digitos(nic)
    
    if not nic_obj:
        st.warning("⚠️ El número ingresado no es válido")
        return
    
    # Cargar todos los datos
    datos_nacional = cargar_padron_nacional(ARCHIVO_PADRON_NACIONAL)
    datos_provincial = cargar_padron_provincial(ARCHIVO_PADRON_PROVINCIAL)
    df_rechazados = cargar_rechazados(ARCHIVO_RECHAZADOS)
    df_proximo_envio = cargar_proximo_envio(ARCHIVO_PROXIMO_ENVIO)
    df_historial = cargar_historial(ARCHIVO_HISTORIAL)
    df_bajas_no_renovar = cargar_bajas_no_renovar(ARCHIVO_BAJAS_NO_RENOVAR)
    
    # Renderizar cada sección
    _buscar_en_padron_nacional(nic_obj, datos_nacional)
    _buscar_en_padron_provincial(nic_obj, datos_provincial)
    _buscar_en_rechazados(nic_obj, df_rechazados)
    _buscar_en_proximo_envio(nic_obj, df_proximo_envio)
    _buscar_en_bajas_no_renovar(nic_obj, df_bajas_no_renovar)
    _mostrar_historial_notificaciones(nic_obj, df_historial)


def _mostrar_fecha_actualizacion(path: Path):
    """Muestra la fecha de última actualización del padrón."""
    info = obtener_info_archivo(path)
    st.markdown(
        f"""
        <div style="margin-top:6px;">
          <span style="
            background:#E3F2FD;color:#1565C0;padding:4px 10px;border-radius:8px;
            font-weight:600;display:inline-block;font-size:14px;">
            🧾 Datos actualizados: {info['mtime']:%d/%m/%Y %H:%M}
          </span>
        </div>
        """,
        unsafe_allow_html=True
    )


def _aplicar_estilos_busqueda():
    """Aplica estilos CSS personalizados para la búsqueda."""
    st.markdown("""
    <style>
    /* Input de texto */
    div[data-baseweb="input"] > div {
        background-color: white !important;
        color: #0c4b8e !important;
        border: 2px solid #0c4b8e !important;
        border-radius: 10px !important;
        height: 38px !important;
        box-shadow: 0 0 5px rgba(12, 75, 142, 0.15);
    }
    
    /* Botón buscar */
    div.stButton > button:first-child {
        background-color: white !important;
        color: #0c4b8e !important;
        border: 2px solid #0c4b8e !important;
        border-radius: 10px !important;
        height: 38px !important;
        width: 100% !important;
        font-weight: 600 !important;
        font-size: 0.9em !important;
        margin-top: 2px !important;
        transition: all 0.2s ease-in-out !important;
    }
    
    /* Hover */
    div.stButton > button:first-child:hover {
        background-color: #0c4b8e !important;
        color: white !important;
    }
    </style>
    """, unsafe_allow_html=True)


def _buscar_en_padron_nacional(nic: str, datos: dict[str, pd.DataFrame]):
    """Busca el usuario en el padrón nacional."""
    separador_grande()
    st.markdown('<h2 style="color:black;">🧉 Padrón Nacional</h2>', unsafe_allow_html=True)
    
    if not datos:
        st.warning("No se pudo cargar el padrón nacional")
        return
    
    # Identificar hoja principal y hojas de baja
    hoja_padron = next((h for h in datos.keys() if "PADR" in h.upper()), list(datos.keys())[0])
    hojas_baja = [h for h in datos.keys() if h != hoja_padron]
    
    # Buscar en padrón actual
    with st.container(border=True):
        df_nacional = datos[hoja_padron]
        mask = df_nacional.apply(lambda s: s.astype(str).str.contains(nic, regex=False))
        resultados = df_nacional[mask.any(axis=1)]
        
        if not resultados.empty:
            st.markdown(
                '<p style="color:green; font-size:18px;">'
                '<strong>✅ El usuario está actualmente en el padrón <u>NACIONAL</u>.</strong>'
                '</p>',
                unsafe_allow_html=True
            )
            mostrar_dataframe_limpio(resultados)
        else:
            st.markdown(
                '<p style="color:#cc6600; font-size:18px;">'
                '<strong>❌ El usuario NO figura actualmente en el padrón <u>NACIONAL</u>.</strong>'
                '</p>',
                unsafe_allow_html=True
            )
    
    # Buscar en historial de bajas
    with st.container(border=True):
        st.markdown(
            '<h4 style="color:#0c4b8e;">🕵️ Historial de Bajas:</h4>',
            unsafe_allow_html=True
        )
        encontrado = False
        
        for hoja in hojas_baja:
            df_baja = datos[hoja]
            mask = df_baja.apply(lambda s: s.astype(str).str.contains(nic, regex=False))
            resultados = df_baja[mask.any(axis=1)]
            
            if not resultados.empty:
                encontrado = True
                st.markdown(
                    f'<p style="color:red; font-size:16px;">'
                    f'<strong>📄 Aparece en <u>{hoja}</u>:</strong></p>',
                    unsafe_allow_html=True
                )
                mostrar_dataframe_limpio(resultados)
        
        if not encontrado:
            st.markdown(
                '<p style="color:#666666; font-size:16px;">'
                '<em>ℹ️ No se encontró al usuario en el historial de bajas.</em></p>',
                unsafe_allow_html=True
            )


def _buscar_en_padron_provincial(nic: str, df: pd.DataFrame):
    """Busca el usuario en el padrón provincial."""
    separador_grande()
    st.markdown('<h2 style="color: black;">🍇 Padrón Provincial</h2>', unsafe_allow_html=True)
    
    if df.empty:
        st.warning("No se pudo cargar el padrón provincial")
        return
    
    # Buscar en padrón actual
    with st.container(border=True):
        if "_NIC_" in df.columns:
            resultados = df[df["_NIC_"].astype(str).str.contains(nic, regex=False)]
        else:
            # Backup: buscar en todas las columnas
            mask = df.apply(lambda s: s.astype(str).str.contains(nic, regex=False))
            resultados = df[mask.any(axis=1)]
        
        if not resultados.empty:
            if (resultados["Estado"] == "Activo").any():
                st.markdown(
                    '<p style="color:green; font-size:18px;">'
                    '<strong>✅ El usuario está actualmente en el padrón <u>PROVINCIAL</u>.</strong>'
                    '</p>',
                    unsafe_allow_html=True
                )
                activos = resultados[resultados["Estado"] == "Activo"]
                mostrar_dataframe_limpio(activos, ["Estado", "Hoja", "_NIC_"])
            
            if (resultados["Estado"] == "Baja").any():
                st.markdown(
                    '<p style="color:red; font-size:18px;">'
                    '<strong>🕵️ El usuario figura en BAJAS del padrón <u>PROVINCIAL</u>.</strong>'
                    '</p>',
                    unsafe_allow_html=True
                )
                bajas = resultados[resultados["Estado"] == "Baja"]
                mostrar_dataframe_limpio(bajas, ["Estado", "Hoja", "_NIC_"])
        else:
            st.markdown(
                '<p style="color:#cc6600; font-size:18px;">'
                '<strong>❌ El usuario NO figura en el padrón <u>PROVINCIAL</u>.</strong>'
                '</p>',
                unsafe_allow_html=True
            )


def _buscar_en_rechazados(nic: str, df: pd.DataFrame):
    """Busca el usuario en la lista de rechazados."""
    separador_grande()
    st.markdown('<h2 style="color:black;">🚫 Rechazados por TAD</h2>', unsafe_allow_html=True)
    
    with st.container(border=True):
        if df is None or df.empty:
            st.info("No se cargó el archivo de rechazados.")
            return
        
        mask = df.apply(lambda s: s.astype(str).str.contains(nic, regex=False))
        resultados = df[mask.any(axis=1)]
        
        if not resultados.empty:
            st.markdown("### Rechazos por el Ministerio de Salud de la Nación")
            mostrar_dataframe_limpio(resultados)
        else:
            st.markdown(
                '<p style="color:#666666; font-size:16px;">'
                '<em>ℹ️ Este suministro no aparece en el listado de rechazados.</em></p>',
                unsafe_allow_html=True
            )


def _buscar_en_proximo_envio(nic: str, df: pd.DataFrame):
    """Busca el usuario en el próximo envío al MS Provincial."""
    separador_grande()
    st.markdown(
        '<h2 style="color: black;">⬆️ Próximo Envío a MS Provincia</h2>',
        unsafe_allow_html=True
    )
    
    with st.container(border=True):
        st.markdown("### 📤 Próximo envío al Ministerio de Salud (Provincia)")
        
        if df is None or df.empty:
            st.info("No se pudo cargar **Proximo Envio.xlsx**.")
            return
        
        # Detectar columna NIC
        c_nic = pick_col(df, [
            "NIC", "Nº SUMINISTRO", "NRO SUMINISTRO",
            "SUMINISTRO", "N° SUMINISTRO", "NRO. SUMINISTRO"
        ])
        
        if c_nic:
            df["_NIC_STR_"] = df[c_nic].astype(str).map(solo_digitos)
            resultados = df[df["_NIC_STR_"] == nic]
        else:
            mask = df.apply(lambda s: s.astype(str).str.contains(nic, regex=False))
            resultados = df[mask.any(axis=1)]
        
        if not resultados.empty:
            mostrar_dataframe_limpio(resultados, ["_NIC_STR_"])
        else:
            st.markdown(
                '<p style="color:#666666; font-size:16px;">'
                '<em>ℹ️ Este suministro NO está en el listado del próximo envío provincial.</em></p>',
                unsafe_allow_html=True
            )


def _buscar_en_bajas_no_renovar(nic: str, df: pd.DataFrame):
    """Busca el usuario en bajas por NO renovar."""
    separador_grande()
    st.markdown(
        '<h2 style="color:black;">📉 Bajas por NO Renovar en Tandas ("26/08/2025")</h2>',
        unsafe_allow_html=True
    )
    
    with st.container(border=True):
        st.info(
            "ℹ️ Todos los usuarios que al 01-09 no habían presentado documentación "
            "actualizada o disposición aprobatoria, se los da de baja en tandas. "
            "No se les puede realizar renovación provisoria, solamente renovación "
            "en caso de que se emita disposición aprobatoria por el MS de la Nación."
        )
        
        if df.empty:
            st.info("No se encontró el archivo **Bajas por NO Renovar (26-08).xlsx**.")
            return
        
        # Normalizar NIC en el DataFrame
        if "_NIC_" not in df.columns:
            st.warning("No se pudo identificar la columna de NIC en el archivo de bajas.")
            return
        
        # Buscar por NIC
        resultados = df[df["_NIC_"].astype(str) == nic]
        
        if resultados.empty:
            st.caption("ℹ️ Este suministro no figura en el listado de **Bajas por NO Renovar (26-08)**.")
        else:
            # Mostrar información de baja
            hoy = pd.Timestamp.now().normalize()
            fila = resultados.iloc[0]
            fecha_baja = fila.get("_FECHA_BAJA_", pd.NaT)
            
            if not pd.isna(fecha_baja):
                st.markdown(
                    f"""
                    <div style="margin-top:10px; font-size:0.95em; color:#C0392B; font-weight:600;">
                    ℹ️ Se lo dio de baja el <span style="color:#000;">{fecha_baja.strftime("%d/%m/%Y")}</span> 
                    por NO Renovar.
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Calcular estado
                delta = (hoy - fecha_baja.normalize()).days
                if delta >= 0:
                    estado = "🟥 Baja efectiva"
                    color = "#C0392B"
                    texto_metric = f"{delta} días"
                else:
                    estado = "🟨 Baja programada"
                    color = "#F39C12"
                    texto_metric = f"en {abs(delta)} días"
                
                st.markdown(
                    f"""
                    <div style="display:flex;align-items:center;gap:8px;margin:10px 0;">
                    <div style="padding:4px 10px;border-radius:999px;background:{color};color:white;font-weight:600;">
                        {estado}
                    </div>
                    <div style="color:#555;">Fuente: "Bajas por NO Renovar (26-08).xlsx"</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                st.metric("Fecha de baja", fecha_baja.strftime("%d/%m/%Y"))
            else:
                st.caption("ℹ️ El suministro figura en la hoja pero sin fecha de baja registrada.")
            
            # Mostrar tabla
            resultados_limpios = resultados.drop(
                columns=[c for c in ["_NIC_", "_DNI_", "_FECHA_BAJA_RAW_"] if c in resultados.columns],
                errors="ignore"
            )
            st.dataframe(resultados_limpios, use_container_width=True)


def _mostrar_historial_notificaciones(nic: str, df: pd.DataFrame):
    """Muestra el historial de notificaciones del usuario."""
    separador_grande()
    st.markdown(
        '<h2 style="color:black;">📱 Historial de Notificaciones</h2>',
        unsafe_allow_html=True
    )
    
    with st.container(border=True):
        st.markdown("### Estas son todas las notificaciones efectuadas a este usuario")
        
        if df.empty:
            st.info("No se encontró el historial de notificaciones.")
            return
        
        # Filtrar por NIC
        df_usuario = df[df["N° Suministro"].astype(str) == nic]
        
        if df_usuario.empty:
            st.info("ℹ️ Este suministro no tiene notificaciones registradas.")
        else:
            # Resumen de última notificación
            ultima = df_usuario.dropna(subset=["Fecha Notificación"]).head(1)
            if not ultima.empty:
                f = ultima.iloc[0]["Fecha Notificación"]
                tipo = ultima.iloc[0]["Tipo Notificación"]
                estado = ultima.iloc[0]["Estado Notificación"]
                st.success(f"Última notificación: {f:%d/%m/%Y %H:%M} · {tipo} · {estado}")
            
            # Mostrar tabla
            columnas_visibles = [c for c in df_usuario.columns if not df_usuario[c].isna().all()]
            st.dataframe(df_usuario[columnas_visibles], use_container_width=True, hide_index=True)
