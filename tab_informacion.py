"""
Pestaña de INFORMACIÓN - Timeline y evolución del padrón
"""
import streamlit as st
from pathlib import Path

from config import BASE_DIR, ARCHIVO_INDICADOR
from data_loader import cargar_indicador
from ui_components import (
    separador_grande, separador_pequeno, date_badge,
    renderizar_metricas_evolucion, renderizar_grafico_evolucion
)


def renderizar_tab_informacion():
    """Renderiza la pestaña de INFORMACIÓN con evolución y timeline."""
    
    separador_grande()
    
    # ========================================================================
    # EVOLUCIÓN DEL PADRÓN
    # ========================================================================
    st.markdown("### 📈 Evolución del Padrón Nacional de Electrodependientes")
    
    # Intentar cargar desde Base de Datos, sino desde raíz
    path_indicador = ARCHIVO_INDICADOR
    if not path_indicador.exists():
        path_indicador = BASE_DIR / "Indicador UED.xlsx"
    
    df_evolucion = cargar_indicador(path_indicador)
    
    if df_evolucion.empty:
        st.warning(
            f"📁 No se encontró el archivo 'Indicador UED.xlsx' en:\n"
            f"- {ARCHIVO_INDICADOR}\n"
            f"- {BASE_DIR}"
        )
    else:
        # Métricas actuales
        renderizar_metricas_evolucion(df_evolucion)
        
        # Gráfico de evolución
        renderizar_grafico_evolucion(df_evolucion)
    
    separador_grande()
    
    # ========================================================================
    # INFORMACIÓN GENERAL
    # ========================================================================
    st.markdown("### ℹ️ Información General de BAJAS y NOTIFICACIONES")
    
    st.markdown(
        """
        <div style="margin-top:6px; line-height:1.45;">
        
        <div>
        🔸 A fin de mes se da de <b>BAJA</b> a los UED con <b>disposición sin vigencia 
        (vencida o sin disposición) hace más de 6 meses</b> y que no han actualizado 
        en los últimos 6 meses.<br>
        <div style="margin-left:32px; margin-top:2px;">
            <i>Ejemplo:</i> Al 30/06 se da de baja a quienes tengan la disposición 
            vencida al 31/12 del año anterior y que desde el 01/01/25 al 30/06/25 
            no presentaron documentación actualizada.
        </div>
        </div>
        
        <br>
        
        <div>
        🔸 También, dar de baja a los UED <b>notificados</b> para presentar 
        documentación que ya <b>superaron los 60 días</b> sin enviarla.<br>
        <div style="margin-left:32px; margin-top:2px;">
            <i>Ejemplo:</i> Notificado el 10/03; si al 10/05 no envió documentación, 
            corresponde la baja, sin esperar fin de mes.
        </div>
        <div style="margin-left:32px; margin-top:4px;">
            <i>Observación:</i> Esto debería hacerse a fin de mes pero en general 
            se hace en otras fechas, por ende, hay que tener muy en cuenta la fecha 
            exacta que se lo notificó.
        </div>
        </div>
        
        <br>
        
        <div>
        🔹 Por último, se <b>notificará</b> a los UED con disposición vencida que 
        <b>no hayan presentado documentación en los últimos 6 meses</b>.<br>
        <div style="margin-left:32px; margin-top:6px;">
            <i>Ejemplo:</i> Disposición vencida en abril y última documentación de 
            octubre: se notifica a fin de mes; si en 60 días no responde, se da la baja.
        </div>
        <div style="margin-left:32px; margin-top:4px;">
            <i>Observación:</i> El plazo de 60 días comienza a computarse desde la 
            fecha de notificación.
        </div>
        </div>
        
        <br>
        
        <div>
        🔹 Los usuarios que presentaron documentación dentro de los últimos 
        <b>6 meses</b> se consideran en <b>Renovación Provisoria</b>.<br>
        <div style="margin-left:32px; margin-top:6px;">
            <i>Ejemplo:</i> Disposición vencida en marzo, pero documentación enviada 
            en mayo: permanece en Renovación Provisoria.
        </div>
        <div style="margin-left:32px; margin-top:4px;">
            <i>Aclaración:</i> Si el usuario actualizó documentación recientemente, 
            no corresponde iniciar una nueva renovación, dado que se encuentra en 
            situación provisoria. Este período no puede exceder los 6 meses.
        </div>
        </div>
        
        </div>
        """,
        unsafe_allow_html=True
    )
    
    separador_grande()
    
    # ========================================================================
    # PRÓXIMAS ACCIONES
    # ========================================================================
    st.markdown("### 📅 Próximas Acciones")
    separador_pequeno()
    
    _renderizar_proximas_acciones()
    
    separador_grande()
    
    # ========================================================================
    # ÚLTIMAS ACCIONES
    # ========================================================================
    st.markdown("### 🕓 Últimas Acciones")
    separador_pequeno()
    
    _renderizar_ultimas_acciones()
    
    separador_grande()


def _renderizar_proximas_acciones():
    """Renderiza la sección de próximas acciones planificadas."""
    
    # 31/01/2026
    st.markdown(
        date_badge("31/01/2026", "future") +
        """<div style="margin-top:6px; line-height:1.5;">
        🔸 Se dará de <b>BAJA</b> a los UED con <b>DISPOSICIÓN VENCIDA hasta el 31/07</b> 
        o <b>sin disposición</b>, cuya última documentación fue presentada, también, 
        hasta <b>31/07/2025</b>.<br>
        🔸 También se notificará a los UED con <b>disposición vencida en enero</b> que 
        <b>no presentaron documentación en los últimos 6 meses</b>, ya que los que sí 
        presentaron documentación en los últimos 6 meses, deberían encontrarse en 
        condición de <b>RENOVACIÓN PROVISORIA</b>.
        </div>""",
        unsafe_allow_html=True
    )
    
    separador_pequeno()
    
    # 10/02/2026
    st.markdown(
        date_badge("10/02/2026", "future") +
        """<div style="margin-top:6px; line-height:1.5;">
        🔹 Se dará de baja a los UED que se notificaron para que envíen documentación 
        y se cumplieron los 60 días. En este caso, corresponde dar de baja a los UED 
        que se notificó el 10-12, ya que se les venció la disposición en el mes de 
        NOVIEMBRE.
        </div>""",
        unsafe_allow_html=True
    )


def _renderizar_ultimas_acciones():
    """Renderiza el timeline de las últimas acciones realizadas."""
    
    eventos = [
        ("26/08/2025", "past", """
        🔸 Se dio de <b>BAJA (1.ª tanda de 4)</b> a los usuarios con documentación 
        incompleta del año 2024.
        """),
        
        ("11/09/2025", "past", """
        🔸 Se dio de <b>BAJA</b> a todos los usuarios que, al <b>28/02/2025</b>, 
        no tenían disposición o la tenían vencida, y cuya última documentación 
        presentada al EPRE fue en <b>enero o febrero de 2025</b>.<br>
        🔹 Estas notificaciones se enviaron el <b>12/09</b>, <b>17/09</b>, 
        <b>18/09</b> y <b>19/09</b>.
        """),
        
        ("23/09/2025", "past", """
        🔸 Se notificó a todos los usuarios con <b>DISPOSICIÓN VENCIDA al 31/08</b>, 
        que <b>no estaban</b> en la tanda del <b>26/08</b> y que <b>no presentaron 
        documentación en los últimos 6 meses</b>.<br>
        🔹 Se les otorgan <b>60 días</b> para presentar la documentación.<br>
        🔹 Si la presentan, se les realiza una <b>RENOVACIÓN PROVISORIA</b> por 6 meses, 
        plazo en el cual deben obtener la <b>DISPOSICIÓN APROBATORIA</b> definitiva.
        """),
        
        ("26/09/2025", "past", """
        🔸 Se dio de <b>BAJA (2.ª tanda de 4)</b> a los usuarios con documentación 
        incompleta del año 2024.<br>
        🔹 Las próximas tandas serán el <b>26/10</b> y <b>26/11</b>.<br>
        🔹 Estos usuarios tienen <b>bajas programadas</b>, por lo tanto <b>no pueden 
        acceder a una RENOVACIÓN PROVISORIA</b>.<br>
        🔹 La única forma de evitar la baja es presentar una <b>DISPOSICIÓN APROBATORIA</b>.
        """),
        
        ("30/09/2025", "past", """
        🔸 Se dio de <b>BAJA</b> a los UED con <b>DISPOSICIÓN VENCIDA hasta el 31/03</b> 
        o <b>sin disposición</b>, cuya última documentación presentada fue en 
        <b>enero, febrero o marzo</b>.<br>
        🔹 De este conjunto se extraen las tandas del <b>26/08</b> pendientes de 
        notificar (<b>26/10</b> y <b>26/11</b>).<br>
        🔹 También se notificó a los UED con <b>disposición vencida en septiembre</b> 
        que <b>no presentaron documentación en los últimos 6 meses</b>, ya que deberían 
        encontrarse en condición de <b>RENOVACIÓN PROVISORIA</b>.
        """),
        
        ("31/10/2025", "past", """
        🔸 Se dio de <b>BAJA (3.ª tanda de 4)</b> a los usuarios con documentación 
        incompleta del año 2024.<br>
        🔹 La última tanda será el <b>26/11/2025</b>.<br>
        🔹 Estos usuarios tenían <b>bajas programadas</b>, por lo que <b>no pueden 
        acceder a una RENOVACIÓN PROVISORIA</b>.<br>
        🔹 La única forma de evitar la baja era presentar una <b>DISPOSICIÓN 
        APROBATORIA</b> antes de esa fecha.
        """),
        
        ("10/11/2025", "past", """
        🔸 Se dio de <b>BAJA</b> a los UED con <b>DISPOSICIÓN VENCIDA hasta el 
        31/04/25</b> o <b>sin disposición</b>, cuya última documentación presentada 
        fue hasta <b>abril</b>.<br>
        🔹 De este conjunto se extraen las tandas del <b>"26/08"</b> pendientes de 
        notificar (<b>26/11/25</b>).<br>
        🔹 También se notificó a los UED con <b>disposición vencida en octubre</b> 
        que <b>no presentaron documentación en los últimos 6 meses</b>.
        """),
        
        ("25/11/2025", "past", """
        🔸 Se dio de <b>BAJA</b> a los UED que se deberían haber notificado por 
        disposición vencida el 31/08/25 pero como estos se notificaron el 23/09, 
        se los dio de baja en esta fecha.<br>
        🔹 Esto fue para que se cumplan los 60 días para enviar documentación para 
        realizar RENOVACIÓN PROVISORIA.
        """),
        
        ("02/12/2025", "past", """
        🔸 Se dieron de <b>BAJA (4.ª tanda de 4)</b> a los usuarios con documentación 
        incompleta del año 2024.<br>
        🔹 Los usuarios de este grupo <b>("26-08")</b> ya han sido todos dados de baja. 
        Tenían <b>bajas programadas</b>, por lo que <b>no podían acceder a una 
        RENOVACIÓN PROVISORIA</b>.<br>
        🔹 Por lo tanto, esta sección va a ser dada de baja del apartado de 
        <b>"CONSULTAS".</b>
        """),
        
        ("09/12/2025", "past", """
        🔸 Se dio de <b>BAJA</b> a los UED con <b>DISPOSICIÓN VENCIDA hasta el 
        31/05/25</b> o <b>sin disposición</b>, cuya última documentación fue presentada 
        hasta <b>31/05/2025</b>.<br>
        🔹 También se notificó a los UED con <b>disposición vencida en noviembre</b> 
        que <b>no habían presentado documentación en los últimos 6 meses</b>.<br>
        🔹 Por último, se dio de baja a los UED notificados que cumplieron los 60 días.
        """),
        
        ("18/12/2025", "past", """
        🔸 Se dio de <b>BAJA</b> a los UED que se deberían haber notificado por 
        disposición vencida el 30/09/25 pero como estos se notificaron el 13/10/25, 
        se los dio de baja en esta fecha.<br>
        🔹 Esto fue para que se cumplan los 60 días para enviar documentación para 
        realizar RENOVACIÓN PROVISORIA.
        """),
        
        ("15/01/2026", "past", """
        🔸 Se dio de <b>BAJA</b> a los UED que se deberían haber notificado por 
        disposición vencida el 31/10/25 pero como estos se notificaron el 11/11/25, 
        se los dio de baja en esta fecha.<br>
        🔹 Esto fue para que se cumplan los 60 días para enviar documentación para 
        realizar RENOVACIÓN PROVISORIA.
        """),
        
        ("16/01/2026", "past", """
        🔸 Se dio de <b>BAJA</b> a los UED con <b>DISPOSICIÓN VENCIDA hasta el 
        31/06/25</b> o <b>sin disposición</b>, cuya última documentación fue presentada 
        hasta <b>31/06/2025</b>.
        """),
    ]
    
    for fecha, tipo, contenido in eventos:
        st.markdown(
            date_badge(fecha, tipo) + 
            f'<div style="margin-top:6px; line-height:1.5;">{contenido}</div>',
            unsafe_allow_html=True
        )
        separador_pequeno()
