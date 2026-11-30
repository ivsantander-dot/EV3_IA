# Evaluación Parcial N°3 — Observabilidad y Trazabilidad en Agente de IA (Aseguradora del Pacífico)

**Asignatura:** Ingeniería de Soluciones con IA (`ISY1010`)  
**Caso de estudio:** Agente Inteligente de Atención y Gestión — *Aseguradora del Pacífico*  

---

## 1. Descripción del Proyecto

Este repositorio contiene la implementación de **observabilidad, trazabilidad y monitoreo visual** aplicada sobre el agente conversacional desarrollado en la Evaluación Parcial N°2.  

El agente está construido con **LangGraph** y **Groq (`openai/gpt-oss-20b`)**, integrando memoria de corto plazo (`MemorySaver`), recuperación documental (**RAG** con `FAISS`) y herramientas de consulta y escritura sobre registros simulados de pólizas y clientes. Sobre esta arquitectura se incorporó una capa de instrumentación que registra trazas estructuradas en formato JSONL, enmascara datos sensibles y alimenta un dashboard interactivo en **Streamlit**.

---

## 2. Arquitectura y Estructura del Repositorio

```text
EV3_IA/
├── .env                            # Variables de entorno locales (GROQ_API_KEY, ignorado en Git)
├── README.md                       # Documentación técnica y guía de ejecución
├── dashboard/
│   └── app_dashboard.py            # Dashboard interactivo de observabilidad (Streamlit)
├── docs/
│   └── ...                         # Capturas del dashboard, diagramas y documentación de respaldo
├── logs/
│   └── observability_traces.jsonl  # Registro estructurado de trazas y métricas de ejecución
└── src/
    ├── agente_ep2.py               # Definición del agente LangGraph, RAG FAISS y herramientas
    ├── observabilidad.py           # Wrapper de métricas (latencia, memoria, precisión, privacidad)
    └── ejecutar_pruebas.py         # Suite de escenarios con variabilidad de datos
```
--- 

## Instrucciones para Ejecutar el Código

Asegúrate de estar ubicado en la carpeta raíz del proyecto (`EV3_IA`) y tener tu entorno virtual (`.venv`) activado en la terminal de Visual Studio Code.

## Guía Paso a Paso: Desde Cero hasta el Dashboard

Sigue estos pasos en orden desde una terminal abierta en la carpeta raíz `EV3_IA`:

### Paso 1: Crear y activar el entorno virtual
* **Windows (PowerShell):**
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```

### Paso 2: Instalar las librerías necesarias
Con el entorno virtual (`.venv`) activado en la carpeta raíz `EV3_IA`, instala las dependencias del proyecto:
```bash
pip install langchain langchain-groq langchain-community faiss-cpu python-dotenv langgraph streamlit pandas
```

### Paso 3: Configurar la API Key de Groq
Crea un archivo llamado .env en la raíz EV3_IA (al mismo nivel que este README.md) con tu clave de Groq, sin espacios alrededor del =


### Paso 4: Probar el agente base 
Ejecuta el script del agente de Aseguradora del Pacífico para verificar que el modelo, la base RAG con FAISS, la memoria y las herramientas respondan correctamente
```bash
python src/agente_ep2.py
```

### Paso 5: Ejecutar las pruebas de observabilidad y generar los logs
Corre la batería de escenarios con variabilidad de datos para medir precisión, consistencia, frecuencia de errores, latencia, memoria pico y tokens
```bash
python src/ejecutar_pruebas.py
```
### Paso 6: Iniciar el dashboard de monitoreo en Streamlit
Levanta el dashboard visual para revisar los KPIs, gráficos y registros de trazas en el navegador:
```bash
streamlit run dashboard/app_dashboard.py
```

