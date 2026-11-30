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