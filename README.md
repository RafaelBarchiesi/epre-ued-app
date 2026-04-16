# 🏥 Gestión de Usuarios Electrodependientes – EPRE Mendoza

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Pandas](https://img.shields.io/badge/Pandas-data-150458?logo=pandas&logoColor=white)](https://pandas.pydata.org/)

Aplicación web desarrollada para el **Ente Provincial Regulador de la Electricidad (EPRE) de Mendoza**. Permite gestionar y consultar el padrón de Usuarios Electrodependientes (UED) — personas que dependen de equipos eléctricos para su supervivencia.

---

## 🎯 ¿Qué hace?

La app centraliza información de múltiples fuentes Excel en una interfaz web con 3 pestañas:

### 📊 Pestaña INFORMACIÓN
- Evolución histórica del padrón con gráficos interactivos
- Métricas clave: total de usuarios, disposiciones vigentes/vencidas
- Timeline de acciones realizadas (bajas, notificaciones) y próximas fechas
- Reglas de negocio documentadas (plazos de 60 días, renovación provisoria, etc.)

### 🔎 Pestaña CONSULTA
- Búsqueda por número de suministro
- Cruza datos de 6 fuentes simultáneamente:
  - Padrón Nacional y Provincial
  - Historial de bajas
  - Rechazados por TAD (Ministerio de Salud)
  - Próximo envío a MS Provincia
  - Bajas programadas por no renovar
- Muestra estado actual, historial de notificaciones y fechas de baja

### 🛠️ Pestaña SEGUIMIENTO
- Tabla editable del historial de notificaciones por WhatsApp
- Filtros por tipo, fecha y número de suministro
- Edición de estado, observaciones y marcado de visto/respondido
- Guardado directo al archivo Excel

---

## 🏗️ Arquitectura

```
epre-ued-app/
├── app.py                  # Orquestador principal
├── config.py               # Configuración centralizada (rutas, constantes)
├── data_loader.py          # Carga de datos con caché (st.cache_data)
├── ui_components.py        # Componentes de UI reutilizables
├── utils.py                # Funciones auxiliares (normalización, parsing)
├── tab_informacion.py      # Lógica pestaña INFORMACIÓN
├── tab_consulta.py         # Lógica pestaña CONSULTA
├── tab_seguimiento.py      # Lógica pestaña SEGUIMIENTO
├── requirements.txt
└── Base de Datos/          # ← Carpeta con los Excel (no incluida en el repo)
    ├── Padrón Electrodependientes Nacionales - MENDOZA.xlsx
    ├── Padron de Electrodependientes Provinciales.xlsx
    ├── Historial_Notificaciones.xlsx
    ├── Indicador UED.xlsx
    ├── Listado de Electrodependiente rechazados.xlsx
    ├── Proximo Envio.xlsx
    ├── Bajas por NO Renovar (26-08).xlsx
    └── Envíos a MS Provincia.xlsx
```

---

## 🛠️ Tecnologías

| Librería | Uso |
|---|---|
| `Streamlit` | Framework web y componentes UI |
| `Pandas` | Lectura, filtrado y edición de datos Excel |
| `openpyxl` | Escritura de archivos Excel |
| `Pillow` | Renderizado del logo institucional |

---

## ▶️ Cómo correrlo

### 1. Instalá las dependencias
```bash
pip install -r requirements.txt
```

### 2. Configurá las rutas
La app busca los Excel en una carpeta `Base de Datos/` al lado de `app.py`. Podés cambiar la ruta base con una variable de entorno:

```bash
# Windows
set UED_BASE_DIR=C:\ruta\a\tu\carpeta

# Linux / Mac
export UED_BASE_DIR=/ruta/a/tu/carpeta
```

O modificar directamente `BASE_DIR` en `config.py`.

### 3. Ejecutá la app
```bash
streamlit run app.py
```

Se abre automáticamente en `http://localhost:8501`

---

## ⚠️ Notas

- Los archivos Excel con datos reales **no están incluidos** en el repo por privacidad
- La app fue diseñada para uso en Windows, pero corre en cualquier SO
- El caché se actualiza cada 5 minutos (configurable en `config.py`)

---

## 👤 Autor

**Rafael Barchiesi** — Desarrollado para uso interno del EPRE Mendoza.
